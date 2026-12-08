---
title: AI Agents, Tool Use and Multi-Agent Systems
tags: [agents, agentic, tool calling, function calling, multi-agent, mcp, planning, memory, orchestration]
audience: [fda, fde]
---

## What an agent is
- An LLM running in a loop that observes, reasons, chooses actions (tool calls), and repeats until a goal is met or a stop condition triggers.
- Spectrum of autonomy: single LLM call → prompt chain/workflow (fixed steps) → router → tool-using agent → multi-agent system. Use the least autonomy that solves the problem: workflows are more predictable, cheaper and easier to test than open-ended agents.

## Building blocks
- **Tools / function calling**: the model emits structured calls (name + JSON args) that your code executes; results are fed back. Design tools with clear names, descriptions, typed parameters and helpful error messages.
- **Model Context Protocol (MCP)**: open standard (from Anthropic, widely adopted) for exposing tools, resources and prompts to any LLM client via MCP servers; decouples tool integrations from agent frameworks. Agent-to-Agent (A2A) protocols address inter-agent communication.
- **Planning**: ReAct (reason + act interleaved), plan-and-execute, tree search, reflection/self-critique.
- **Memory**: short-term (conversation/context), working scratchpad, long-term (vector store, key–value facts, episodic summaries).
- **State & control flow**: graphs/state machines with checkpoints, retries, human approval steps.

## Common agent patterns
- Prompt chaining, routing, parallelisation (sectioning/voting), orchestrator–workers, evaluator–optimiser (generate → critique → refine).
- Multi-agent: supervisor/hierarchical, swarm/handoff, debate, specialist teams (e.g. architect + engineer + reviewer).
- Computer-use and browser agents for UI automation; coding agents that edit repos and run tests.

## Frameworks and platforms
- Code-first: LangGraph, LlamaIndex Workflows/Agents, OpenAI Agents SDK, Anthropic Claude Agent SDK, Google ADK, Microsoft Semantic Kernel / AutoGen (Agent Framework), CrewAI, Pydantic AI, smolagents, DSPy (programmatic prompt optimisation), Haystack.
- Managed: AWS Bedrock Agents/AgentCore, Azure AI Foundry Agent Service, Vertex AI Agent Builder/Agent Engine, OpenAI Assistants/Responses API, Salesforce Agentforce, ServiceNow, Copilot Studio.
- Rule of thumb: start with plain code + an LLM SDK; adopt a framework when you need durable state, branching, human-in-the-loop or observability it provides.

## Production concerns
- **Reliability**: step limits, timeouts, idempotent tools, retries with backoff, validation of tool args, deterministic fallbacks.
- **Safety**: least-privilege tool permissions, sandboxed code execution, human approval for irreversible or high-impact actions (payments, emails, deletes), allow-lists for URLs/commands.
- **Prompt injection**: treat tool outputs and retrieved content as untrusted data; isolate privileged actions.
- **Observability**: trace every step (inputs, outputs, tool calls, tokens, latency) with LangSmith, Langfuse, Arize Phoenix, Braintrust, OpenTelemetry GenAI conventions.
- **Evaluation**: task success rate, trajectory correctness, tool-call accuracy, cost and steps per task, on a scenario suite; simulate users for multi-turn agents.
- **Cost control**: cap iterations, cache, use small models for sub-steps, summarise history.
