from agents.planner import create_plan
from agents.executor import Executor
from agents.verifier import verify

def main():
    task = input("Enter task: ")

    plan = create_plan(task)

    executor = Executor()
    result = executor.execute(plan)

    if result["status"] == "waiting_for_user":
        print(f"Missing input: {result['missing']}")
        user_value = input("Please provide the value: ")

        # simple resume logic (inject value)
        step = plan["steps"][0]
        if step["missing"][0] == "path":
            plan["steps"] = [
                {
                    "tool": "FileTool",
                    "action": "read_file",
                    "params": {"path": user_value}
                }
            ]
        result = executor.execute(plan)

    final_response = verify(task, result)
    print("\nFinal Answer:\n", final_response)

if __name__ == "__main__":
    main()
