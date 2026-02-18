from agents.orchestrator import OrchestratorAgent


def main():
    orchestrator = OrchestratorAgent()

    task = input("Enter task: ")

    print(f"\nAgent: {orchestrator.name}")
    print(f"Task: {task}\n")

    result, tool = orchestrator.execute_task(task)

    print("\nFinal Result:\n")
    print(result)
    if tool:
        print(f"\nTool output: {tool}")

    if orchestrator.analyze_task(task).get("requires_tools"):
        print("\n(Note: external tool was used during reasoning.)")


if __name__ == "__main__":
    main()
