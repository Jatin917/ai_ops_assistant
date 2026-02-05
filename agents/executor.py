from tools.weather_tool import get_weather
from tools.file_tool import read_file


class Executor:
    async def execute(self, plan):
        context = {}

        for step in plan.get("steps", []):
            if step.get("type") == "needs_input":
                return {
                    "status": "waiting_for_user",
                    "missing": step["missing"],
                    "reason": step["reason"],
                }

            try:
                if step["tool"] == "WeatherTool":
                    context["weather"] = await get_weather(**step["params"])

                elif step["tool"] == "FileTool":
                    context["file_content"] = read_file(**step["params"])

            except Exception as e:
                return {
                    "status": "error",
                    "error": str(e),
                }

        return {
            "status": "success",
            "context": context,
        }
