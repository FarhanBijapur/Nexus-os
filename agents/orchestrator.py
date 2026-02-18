"""
Orchestrator agent responsible for high-level task analysis and execution.
"""

from __future__ import annotations

import json
import time
import re
from typing import Any, Dict, List, Tuple

from agents.base_agent import BaseAgent
from agents.research_agent import ResearchAgent
from core.llm import generate_response
from memory.vector_store import VectorMemory
from utils.tools import run_tool


class OrchestratorAgent(BaseAgent):

    def __init__(self) -> None:

        super().__init__(
            name="OrchestratorAgent",
            role="Central intelligence coordinating Nexus OS cognitive pipeline."
        )

        self.research_agent = ResearchAgent()
        self.memory = VectorMemory()

    # =====================================================
    # EXECUTION WITH TRACE
    # =====================================================

    def execute_task_with_trace(
        self,
        task: str,
        analysis: Dict[str, Any] | None = None
    ) -> Tuple[str, str, List[str]]:  # (result, tool_output, trace)

        trace: List[str] = []

        def emit(msg: str):
            timestamp = time.strftime("%H:%M:%S")
            trace.append(f"[{timestamp}] {msg}")

        emit("Mission handshake initiated.")

        if analysis is None:
            emit("Analyzing directive intent.")
            analysis = self.analyze_task(task)

        emit(f"Execution plan created: {len(analysis.get('execution_plan', []))} steps.")

        emit("Querying semantic memory.")
        memories = self.memory.retrieve(task)
        emit(f"Retrieved {len(memories)} memories.")

        emit("Executing reasoning pipeline.")

        if analysis.get("requires_tools"):
            emit("Invoking external tool (calculator)")

        result, tool_out = self.execute_task(task, analysis)

        if analysis.get("requires_tools") and tool_out:
            emit(f"Tool output: {tool_out}")

        emit("Storing episodic memory.")
        emit("Mission completed successfully.")

        # attach tool output to trace if present
        if analysis.get("requires_tools") and tool_out:
            trace.append(f"[TOOL] {tool_out}")
        return result, tool_out, trace


    # =====================================================
    # TASK ANALYSIS
    # =====================================================

    def analyze_task(self, task: str) -> Dict[str, Any]:

        instruction = f"""
Analyze the task and return STRICT JSON only.

FORMAT:

{{
 "task_type": "...",
 "requires_research": true,
 "requires_reasoning": true,
 "requires_tools": false,
 "complexity": "low | medium | high",
 "execution_plan": [
   "step 1",
   "step 2",
   "step 3"
 ]
}}

Task:
{task}
"""

        try:
            raw = generate_response(instruction)
            parsed = self._parse_json(raw, task)
        except Exception as exc:  # defensive: network errors, API issues, etc.
            # fall back to a generic analysis and log the exception
            print(f"[Orchestrator] analysis failed: {exc}")
            parsed = self._fallback(task)

        # quick heuristic: if task mentions math or contains simple
        # arithmetic, flip the tools flag so the pipeline will attempt to
        # call the calculator during execution. this isn't smart, but it's a
        # useful demo for hackathon purposes.
        lowered = task.lower()
        if any(token in lowered for token in ("calculate", "math", "compute")) or re.search(r"\d+\s*[-+*/]\s*\d+", task):
            parsed["requires_tools"] = True

        return parsed


    # =====================================================
    # EXECUTION PIPELINE
    # =====================================================

    def execute_task(
        self,
        task: str,
        analysis: Dict[str, Any]
    ) -> Tuple[str, str]:  # (result, tool_output)

        memories = self.memory.retrieve(task)

        memory_context = "\n".join(memories)

        research_data = ""

        if analysis.get("requires_research"):
            research_data = self.research_agent.research(task)

        plan = "\n".join(
            f"- {step}" for step in analysis.get("execution_plan", [])
        )

        # if tools were requested include their output in the prompt
        tool_output = ""
        if analysis.get("requires_tools"):
            try:
                tool_output = run_tool("calculator", task)
            except Exception as exc:  # pragma: no cover - defensive
                tool_output = f"[tool error: {exc}]"

        prompt = f"""
You are Nexus OS autonomous intelligence.

Return STRICT MARKDOWN output using EXACT structure below.

## Executive Summary
2–4 sentence overview.

## Key Analysis
Bullet points.

## Technical Details
Detailed explanation.

## Conclusion
Final answer or recommendation.

---

TASK:
{task}

MEMORY:
{memory_context}

RESEARCH:
{research_data}

TOOLS:
{tool_output}

PLAN:
{plan}
"""

        try:
            raw = generate_response(prompt)
            clean = self._sanitize(raw)
        except Exception as exc:  # pragma: no cover - defensive
            print(f"[Orchestrator] execution failed: {exc}")
            clean = "[error generating response]"

        memory_entry = f"Task: {task}\nResult: {clean}\nTool: {tool_output}" if tool_output else f"Task: {task}\nResult: {clean}"
        self.memory.store(memory_entry)
        return clean, tool_output


    # =====================================================
    # SANITIZE
    # =====================================================

    def _sanitize(self, text: str) -> str:

        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'\n\s*\n+', '\n\n', text)

        return text.strip()


    # =====================================================
    # JSON PARSER
    # =====================================================

    def _parse_json(self, raw: str, task: str) -> Dict[str, Any]:

        try:
            parsed = json.loads(raw)

        except:

            start = raw.find("{")
            end = raw.rfind("}")

            if start != -1 and end != -1:
                parsed = json.loads(raw[start:end+1])
            else:
                parsed = self._fallback(task)

        if "execution_plan" in parsed:

            parsed["execution_plan"] = [
                self._sanitize(step)
                for step in parsed["execution_plan"]
            ]

        return parsed


    # =====================================================
    # FALLBACK
    # =====================================================

    def _fallback(self, task: str):

        return {
            "task_type": "mixed",
            "requires_research": True,
            "requires_reasoning": True,
            "requires_tools": False,
            "complexity": "medium",
            "execution_plan": [
                "Analyze task",
                "Retrieve memory",
                "Research topic",
                "Reason and generate output"
            ]
        }
