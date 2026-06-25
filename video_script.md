# Video Script: Agentic AI System Overview

## Introduction (0:00 - 0:30)
**Visual:** Title slide "Agentic AI System: Architecture and Demo".
**Audio:** Hello! Today I’m presenting the Agentic AI System, a modular framework designed to handle complex user requests by decomposing them into manageable steps and orchestrating specialized agents. Our goal was to build a transparent, non-black-box system that handles failures gracefully and implements manual batching for efficiency.

## System Architecture (0:30 - 1:15)
**Visual:** Architecture diagram showing Orchestrator, Task Decomposer, and Specialized Agents (Retriever, Analyzer, Writer).
**Audio:** The system follows a pipeline-based architecture. It starts with the **Orchestrator**, which uses a **Task Decomposer** to break down the user's prompt. Each step is then assigned to a specialized agent. We have a **Retriever** for data gathering, an **Analyzer** for processing, and a **Writer** for final synthesis. Communication happens asynchronously to ensure high performance and streaming capabilities.

## Live Demo: Success Case (1:15 - 2:30)
**Visual:** Terminal screen showing `python3 orchestrator_v2.py` running with a complex prompt like "Research the impact of remote work on productivity and write a summary."
**Audio:** Let's see it in action. I’m inputting a multi-part request. Notice how the Orchestrator immediately identifies the discrete steps: research, analysis, and writing. As each agent works, partial results are streamed to the console. This provides immediate feedback to the user while the full task completes in the background.

## Failure Handling Case (2:30 - 3:30)
**Visual:** Terminal screen showing a failure case where the Retriever agent "fails" (simulated or real).
**Audio:** Reliability is key. In this demo, I've simulated a failure in the Retriever agent—perhaps due to a rate limit or network issue. Instead of the whole system crashing, the Orchestrator catches the exception, logs the error, and attempts a retry. If retries fail, it provides a meaningful error message to the user, allowing for manual intervention or alternative paths.

## Manual Batching & Trade-offs (3:30 - 4:30)
**Visual:** Code snippet of the `batch_process` method in `agents.py`.
**Audio:** Unlike black-box frameworks, we implemented manual batching logic. This allows us to group similar sub-tasks together, reducing the number of API calls and improving throughput. We chose this over automated abstractions to maintain full control over the execution flow and cost.

## Conclusion (4:30 - 5:00)
**Visual:** Summary slide with GitHub repo link.
**Audio:** In summary, this system demonstrates a robust approach to agentic orchestration with clear separation of concerns and resilient error handling. Thank you for watching!
