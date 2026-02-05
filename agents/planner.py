import json
import re
from llm.client import call_llm, call_llm_async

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
            "description": "Read a file from disk by type: text (.txt, .json, .md, .py, .csv, etc.), PDF (extracts text), or get a description for images/binary. Path can be absolute or relative.",
            "actions": [
                {"name": "read_file", "params": ["path"], "optional_params": ["encoding"]}
            ]
        },
        {
            "name": "GitHubTool",
            "description": "Search GitHub repositories. Returns repos with name, stars, description, language.",
            "actions": [
                {"name": "search_repositories", "params": ["query"], "optional_params": ["sort", "per_page"]}
            ]
        },
        {
            "name": "NewsTool",
            "description": "Fetch latest news headlines by topic (e.g. technology, sports, or a keyword).",
            "actions": [
                {"name": "get_headlines", "params": ["topic"], "optional_params": ["limit"]}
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
- Output VALID JSON ONLY. No markdown, no code fences, no extra text.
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


def _extract_json(text):
    """Extract JSON from LLM output (handles markdown code blocks and extra text)."""
    if not text or not text.strip():
        raise ValueError("Empty LLM response")
    text = text.strip()
    # Strip ```json ... ``` or ``` ... ```
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if match:
        text = match.group(1).strip()
    # Find first { and last }
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError(f"No JSON object found in response: {text[:200]!r}")
    return json.loads(text[start : end + 1])


def create_plan(user_task):
    user_prompt = f"""
User task:
{user_task}

Tool manifest:
{json.dumps(TOOL_MANIFEST)}
"""
    output = call_llm(SYSTEM_PROMPT, user_prompt)
    return _extract_json(output)


async def create_plan_async(user_task):
    user_prompt = f"""
User task:
{user_task}

Tool manifest:
{json.dumps(TOOL_MANIFEST)}
"""
    output = await call_llm_async(SYSTEM_PROMPT, user_prompt)
    return _extract_json(output)
