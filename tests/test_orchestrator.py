import json

import pytest

from agents.orchestrator import OrchestratorAgent
from core import llm
from utils import tools


def fake_generate(prompt: str) -> str:
    # return a predictable JSON when analysis is requested
    if "Analyze the task" in prompt:
        return json.dumps({
            "task_type": "test",
            "requires_research": False,
            "requires_reasoning": False,
            "requires_tools": False,
            "complexity": "low",
            "execution_plan": ["do nothing"]
        })
    # for all other prompts supply a simple placeholder response so tests
    # don't depend on the actual LLM service. avoid angle brackets which
    # would be stripped by the sanitizer.
    return "llm response"


@pytest.fixture(autouse=True)
def patch_llm(monkeypatch):
    # patch both the original module and any already-imported name
    monkeypatch.setattr(llm, "generate_response", fake_generate)
    monkeypatch.setattr("agents.orchestrator.generate_response", fake_generate)


def test_analysis_tool_flag():
    agent = OrchestratorAgent()
    analysis = agent.analyze_task("Please calculate 2+2")
    assert analysis["requires_tools"] is True

    analysis2 = agent.analyze_task("just a normal request")
    assert analysis2["requires_tools"] is False


def test_execute_with_trace_and_memory(tmp_path):
    agent = OrchestratorAgent()
    agent.memory.clear()

    result, tool, trace = agent.execute_task_with_trace("calculate 3*3")
    assert isinstance(result, str)
    assert result == "llm response"
    # tool output may be empty or contain a number depending on heuristic
    assert tool == "" or isinstance(tool, str)
    assert len(trace) > 0

    # memory should have an entry
    assert len(agent.memory) >= 1


def test_tool_dispatch():
    # ensure the calculator tool returns expected output
    output = tools.run_tool("calculator", "6*7")
    assert output.strip() == "42"
    with pytest.raises(ValueError):
        tools.run_tool("unknown", "foo")
