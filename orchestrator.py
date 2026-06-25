import asyncio
import uuid
import json
from enum import Enum
from typing import List, Dict, Any, Optional

class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

class AgentType(Enum):
    RETRIEVER = "retriever"
    ANALYZER = "analyzer"
    WRITER = "writer"

class SubTask:
    def __init__(self, agent_type: AgentType, description: str, inputs: Dict[str, Any] = None):
        self.id = str(uuid.uuid4())
        self.agent_type = agent_type
        self.description = description
        self.inputs = inputs or {}
        self.outputs = {}
        self.status = TaskStatus.PENDING
        self.retries = 0
        self.max_retries = 3

class Task:
    def __init__(self, user_request: str):
        self.id = str(uuid.uuid4())
        self.user_request = user_request
        self.sub_tasks: List[SubTask] = []
        self.status = TaskStatus.PENDING
        self.result = None

class Orchestrator:
    def __init__(self):
        self.tasks: Dict[str, Task] = {}

    async def decompose_task(self, task: Task):
        # Mock decomposition logic for demonstration
        # In a real system, this would use an LLM
        print(f"Decomposing task: {task.user_request}")
        
        # Simple rule-based decomposition for demo
        if "report" in task.user_request.lower():
            task.sub_tasks = [
                SubTask(AgentType.RETRIEVER, "Gather information on the topic"),
                SubTask(AgentType.ANALYZER, "Analyze gathered information"),
                SubTask(AgentType.WRITER, "Draft the report based on analysis")
            ]
        else:
            task.sub_tasks = [
                SubTask(AgentType.RETRIEVER, "Search for relevant data"),
                SubTask(AgentType.WRITER, "Summarize the findings")
            ]
        
        task.status = TaskStatus.IN_PROGRESS
        print(f"Task decomposed into {len(task.sub_tasks)} sub-tasks.")

    async def execute_sub_task(self, sub_task: SubTask, context: Dict[str, Any]):
        print(f"Executing sub-task {sub_task.id} with agent {sub_task.agent_type.value}: {sub_task.description}")
        sub_task.status = TaskStatus.IN_PROGRESS
        
        # Simulate agent execution with potential for failure
        try:
            await asyncio.sleep(1) # Simulate work
            
            # Simulate a failure case
            if "fail" in sub_task.description.lower() and sub_task.retries < 2:
                raise Exception("Simulated agent failure")
            
            # Mock results
            if sub_task.agent_type == AgentType.RETRIEVER:
                sub_task.outputs = {"data": f"Retrieved data for {sub_task.description}"}
            elif sub_task.agent_type == AgentType.ANALYZER:
                sub_task.outputs = {"analysis": f"Analysis of {context.get('data', 'nothing')}"}
            elif sub_task.agent_type == AgentType.WRITER:
                sub_task.outputs = {"content": f"Written content based on {context.get('analysis', 'nothing')}"}
            
            sub_task.status = TaskStatus.COMPLETED
            print(f"Sub-task {sub_task.id} completed.")
            return sub_task.outputs
            
        except Exception as e:
            print(f"Sub-task {sub_task.id} failed: {e}")
            if sub_task.retries < sub_task.max_retries:
                sub_task.retries += 1
                print(f"Retrying sub-task {sub_task.id} (Attempt {sub_task.retries}/{sub_task.max_retries})...")
                return await self.execute_sub_task(sub_task, context)
            else:
                sub_task.status = TaskStatus.FAILED
                print(f"Sub-task {sub_task.id} failed after maximum retries.")
                raise e

    async def run_task(self, user_request: str):
        task = Task(user_request)
        self.tasks[task.id] = task
        
        await self.decompose_task(task)
        
        context = {}
        for sub_task in task.sub_tasks:
            try:
                # Manual batching: processing sub-tasks sequentially in this demo
                # but could be modified for parallel execution in batches
                result = await self.execute_sub_task(sub_task, context)
                context.update(result)
                # Stream partial result
                print(f"--- STREAMING PARTIAL RESULT: {json.dumps(result)} ---")
            except Exception as e:
                task.status = TaskStatus.FAILED
                print(f"Task {task.id} failed during sub-task execution.")
                return f"Task failed: {e}"
        
        task.status = TaskStatus.COMPLETED
        task.result = context.get("content", "Task completed with no final written output.")
        print(f"Task {task.id} completed successfully.")
        return task.result

async def main():
    orchestrator = Orchestrator()
    
    print("--- SCENARIO 1: SUCCESSFUL TASK ---")
    result1 = await orchestrator.run_task("Generate a report on AI trends")
    print(f"Final Result 1: {result1}\n")
    
    print("--- SCENARIO 2: TASK WITH FAILURE AND RETRY ---")
    # Manually creating a task that will trigger the mock failure
    task2 = Task("A task that will fail and then succeed")
    orchestrator.tasks[task2.id] = task2
    task2.sub_tasks = [
        SubTask(AgentType.RETRIEVER, "This sub-task will FAIL initially"),
        SubTask(AgentType.WRITER, "This will be the final output")
    ]
    task2.status = TaskStatus.IN_PROGRESS
    
    context = {}
    for sub_task in task2.sub_tasks:
        try:
            result = await orchestrator.execute_sub_task(sub_task, context)
            context.update(result)
            print(f"--- STREAMING PARTIAL RESULT: {json.dumps(result)} ---")
        except Exception as e:
            task2.status = TaskStatus.FAILED
            print(f"Task {task2.id} failed.")
            break
    
    if task2.status == TaskStatus.COMPLETED:
        task2.result = context.get("content", "Task completed.")
        print(f"Final Result 2: {task2.result}")

if __name__ == "__main__":
    asyncio.run(main())
