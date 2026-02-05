import asyncio
from agents.planner import create_plan_async
from agents.executor import Executor
from agents.verifier import verify_async


async def main():
    task = input("Enter task: ")

    plan = await create_plan_async(task)
    print("plan", plan)

    executor = Executor()
    result = await executor.execute(plan)

    if result["status"] == "waiting_for_user":
        print(f"Missing input: {result['missing']}")
        user_value = input("Please provide the value: ")

        step = plan["steps"][0]
        if step["missing"][0] == "path":
            plan["steps"] = [
                {
                    "tool": "FileTool",
                    "action": "read_file",
                    "params": {"path": user_value}
                }
            ]
        result = await executor.execute(plan)

    final_response = await verify_async(task, result)
    print("\nFinal Answer:\n", final_response)


if __name__ == "__main__":
    asyncio.run(main())
