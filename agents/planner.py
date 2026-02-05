import json
from llm.client import call_llm

TOOL_MANIFEST = {
    "tools": [
        {
            "name": "WeatherTool",
            "description": "Get current weather for a city",
            "actions": [
                {"name": "get_weather", "params": ["city"]}
            ]
        },
        {
            "name": "FileTool",
            "description": "Read a text file from disk",
            "actions": [
                {"name": "read_file", "params": ["path"]}
            ]
        }
    ]
}

SYSTEM_PROMPT = """
You are a Planner Agent.

Convert a user task into a JSON execution plan.

Rules:
- Use ONLY provided tools
- Do NOT execute anything
- Output VALID JSON ONLY
- Each step must contain: tool, action, params
- If required info is missing, output:
  {
    "steps": [
      {
        "type": "needs_input",
        "missing": ["field"],
        "reason": "why"
      }
    ]
  }

Available tools:
"""

def create_plan(user_task):
    user_prompt = f"""
User task:
{user_task}

Tool manifest:
{json.dumps(TOOL_MANIFEST)}
"""
    output = call_llm(SYSTEM_PROMPT, user_prompt)
    return json.loads(output)
