import asyncio
import uuid
import json
from enum import Enum
from typing import List, Dict, Any
from agents import RetrieverAgent, AnalyzerAgent, WriterAgent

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

class Orchestrator:
    def __init__(self, agents=None):
        if agents:
            self.agents = agents
        else:
            self.agents = {
                AgentType.RETRIEVER: RetrieverAgent("Retriever-1"),
                AgentType.ANALYZER: AnalyzerAgent("Analyzer-1"),
                AgentType.WRITER: WriterAgent("Writer-1")
            }

    async def decompose(self, request: str) -> List[SubTask]:
        # Manual decomposition logic
        print(f"[Orchestrator] Decomposing request: {request}")
        return [
            SubTask(AgentType.RETRIEVER, "Fetch market data for AI 2024"),
            SubTask(AgentType.RETRIEVER, "Fetch competitor data for AI 2024"),
            SubTask(AgentType.ANALYZER, "Synthesize all fetched data"),
            SubTask(AgentType.WRITER, "Generate final executive summary")
        ]

    async def execute_batch(self, sub_tasks: List[SubTask], context: Dict[str, Any]):
        """Manual batching logic: executes a group of tasks concurrently."""
        print(f"[Orchestrator] Executing batch of {len(sub_tasks)} sub-tasks...")
        
        async def run_with_retry(st: SubTask):
            while st.retries <= st.max_retries:
                try:
                    agent = self.agents[st.agent_type]
                    # Pass context as inputs
                    result = await agent.execute(st.description, context)
                    st.outputs = result
                    st.status = TaskStatus.COMPLETED
                    print(f"  - Sub-task {st.id} ({st.agent_type.value}) COMPLETED")
                    return result
                except Exception as e:
                    st.retries += 1
                    print(f"  - Sub-task {st.id} FAILED (Attempt {st.retries}). Error: {e}")
                    if st.retries > st.max_retries:
                        st.status = TaskStatus.FAILED
                        raise e
                    await asyncio.sleep(1) # Backoff

        # Execute all tasks in the batch concurrently
        results = await asyncio.gather(*(run_with_retry(st) for st in sub_tasks))
        
        # Merge results back into context
        for res in results:
            context.update(res)
        
        # Stream batch completion
        print(f"[STREAM] Batch completed. Current context keys: {list(context.keys())}")

    async def run(self, request: str):
        sub_tasks = await self.decompose(request)
        context = {}
        
        # Explicit Pipeline Management:
        # 1. Retrieval Batch (Parallel)
        retrieval_tasks = [st for st in sub_tasks if st.agent_type == AgentType.RETRIEVER]
        await self.execute_batch(retrieval_tasks, context)
        
        # 2. Analysis Step (Sequential or Batch)
        analysis_tasks = [st for st in sub_tasks if st.agent_type == AgentType.ANALYZER]
        await self.execute_batch(analysis_tasks, context)
        
        # 3. Writing Step
        writing_tasks = [st for st in sub_tasks if st.agent_type == AgentType.WRITER]
        await self.execute_batch(writing_tasks, context)
        
        print("\n[Orchestrator] All steps completed successfully.")
        print(f"FINAL RESULT: {context.get('final_content')}")

if __name__ == "__main__":
    orchestrator = Orchestrator()
    asyncio.run(orchestrator.run("Generate a complex AI market report"))
