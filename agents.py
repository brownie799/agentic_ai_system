import asyncio
import random
from typing import Dict, Any

class BaseAgent:
    def __init__(self, name: str):
        self.name = name

    async def execute(self, description: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("Subclasses must implement execute")

class RetrieverAgent(BaseAgent):
    async def execute(self, description: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(random.uniform(0.5, 1.5))
        return {"retrieved_data": f"Extracted information for: {description}"}

class AnalyzerAgent(BaseAgent):
    async def execute(self, description: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(random.uniform(0.8, 2.0))
        data = inputs.get("retrieved_data", "no data provided")
        return {"analysis_results": f"Deep analysis of [{data}] based on {description}"}

class WriterAgent(BaseAgent):
    async def execute(self, description: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(random.uniform(1.0, 2.5))
        analysis = inputs.get("analysis_results", "no analysis provided")
        return {"final_content": f"Structured report using analysis: {analysis}"}
