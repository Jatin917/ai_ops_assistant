from tools.weather_tool import get_weather
from tools.file_tool import read_file
from tools.github_tool import search_repositories
from tools.news_tool import get_headlines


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

                elif step["tool"] == "GitHubTool":
                    context["repositories"] = await search_repositories(**step["params"])

                elif step["tool"] == "NewsTool":
                    context["headlines"] = await get_headlines(**step["params"])

            except Exception as e:
                return {
                    "status": "error",
                    "error": str(e),
                }

        return {
            "status": "success",
            "context": context,
        }
