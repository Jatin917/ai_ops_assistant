import inspect
from tools.weather_tool import get_weather
from tools.file_tool import read_file, search_text
from tools.github_tool import search_repositories
from tools.news_tool import get_headlines

TOOL_REGISTRY = {
    "WeatherTool": {"get_weather": get_weather},
    "FileTool": {"read_file": read_file, "search_text": search_text},
    "GitHubTool": {"search_repositories": search_repositories},
    "NewsTool": {"get_headlines": get_headlines},
}

class Executor:
    async def execute(self, plan):
        context = {}

        for step in plan.get("steps", []):

            # Handle missing input
            if step.get("type") == "needs_input":
                return {
                    "status": "waiting_for_user",
                    "missing": step["missing"],
                    "reason": step["reason"],
                }

            step_id = step.get("id", f"step_{len(context) + 1}")
            tool_name = step["tool"]
            action = step.get("action")
            params = step.get("params", {})

            # 🔹 Resolve references like {{step_1.output}}
            resolved_params = {}
            for key, value in params.items():
                if isinstance(value, str) and value.startswith("{{"):
                    ref_step = value.replace("{{", "").replace("}}", "")
                    resolved_params[key] = context.get(ref_step)
                else:
                    resolved_params[key] = value

            try:
                tool_entry = TOOL_REGISTRY[tool_name]
                if isinstance(tool_entry, dict):
                    if not action:
                        raise KeyError(f"Missing action for tool: {tool_name}")
                    tool_fn = tool_entry[action]
                else:
                    # Backward-compat: tool maps directly to callable
                    tool_fn = tool_entry

                # Check if function is async using inspect
                if inspect.iscoroutinefunction(tool_fn):
                    output = await tool_fn(**resolved_params)
                else:
                    output = tool_fn(**resolved_params)

                context[f"{step_id}.output"] = output

            except Exception as e:
                return {
                    "status": "error",
                    "step": step_id,
                    "error": str(e),
                }

        return {
            "status": "success",
            "context": context,
        }
