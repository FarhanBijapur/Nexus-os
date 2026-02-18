import logging
from agents.orchestrator import OrchestratorAgent

# enable basic logging so orchestrator info messages are visible
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

def main():
    orchestrator = OrchestratorAgent()

    task = input("Enter task: ")

    print(f"\nAgent: {orchestrator.name}")
    print(f"Task: {task}\n")

    # Prefer the new structured `run()` method which uses MemoryAgent
    if hasattr(orchestrator, "run"):
        out = orchestrator.run(task)
        context_used = out.get("context_used", [])
        plan = out.get("plan")
        result = out.get("result")
        timings = out.get("timings", {})

        if context_used:
            print("=== MEMORY CONTEXT USED ===")
            for i, mem in enumerate(context_used, 1):
                print(f"\n[Memory {i}]")
                print(mem[:300])  # truncate to 300 chars
                if len(mem) > 300:
                    print("...")
            print()

        print("=== GENERATED PLAN ===")
        print(plan)

        print("\n=== EXECUTION RESULT ===")
        print(result)

        print("\n=== TIMINGS (seconds) ===")
        for k, v in timings.items():
            try:
                print(f" - {k}: {v:.4f}")
            except Exception:
                print(f" - {k}: {v}")
    else:
        # fallback for legacy code
        result, tool = orchestrator.execute_task(task)

        print("\nFinal Result:\n")
        print(result)
        if tool:
            print(f"\nTool output: {tool}")

        if orchestrator.analyze_task(task).get("requires_tools"):
            print("\n(Note: external tool was used during reasoning.)")
