import asyncio
import uuid
from typing import Dict, Any
from agents import RetrieverAgent, AnalyzerAgent, WriterAgent
from orchestrator_v2 import Orchestrator

class FailingRetrieverAgent(RetrieverAgent):
    async def execute(self, description: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
        print(f"  [SIMULATED FAILURE] Agent {self.name} failing for: {description}")
        raise Exception("Network timeout while fetching data")

async def main():
    # Use the failing agent to demonstrate failure handling
    from orchestrator_v2 import AgentType
    agents = {
        AgentType.RETRIEVER: FailingRetrieverAgent("retriever"),
        AgentType.ANALYZER: AnalyzerAgent("analyzer"),
        AgentType.WRITER: WriterAgent("writer")
    }
    
    orchestrator = Orchestrator(agents)
    request = "This request will fail during the retrieval phase."
    
    print(f"--- STARTING FAILURE DEMO ---")
    try:
        result = await orchestrator.run(request)
        print(f"Final Result: {result}")
    except Exception as e:
        print(f"--- SYSTEM CAUGHT ERROR: {e} ---")

if __name__ == "__main__":
    asyncio.run(main())
