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
                {"name": "read_file", "params": ["path"], "optional_params": ["encoding"]},
                {"name": "search_text", "params": ["text", "query"], "optional_params": ["case_sensitive", "max_matches"]},
            ]
        },
        {
            "name": "GitHubTool",
            "description": "Search GitHub repositories, search for code snippets, can find number of stars in any repository. Returns repos with name, stars, description, language.",
            "actions": [
                {"name": "search_repositories", "params": ["query"], "optional_params": ["sort", "per_page"]},
                {"name": "search_code", "params": ["query"], "optional_params": ["language", "file_type"]},
                {"name": "get_stars", "params": ["repository_name"]}
            ]
        }
    ]
}


SYSTEM_PROMPT = """
You are a Planner Agent.

Your job is to convert a user's task into a step-by-step execution plan.

You are given:
- A user task
- A list of available tools with actions and parameters

OUTPUT RULES (STRICT):
- Output VALID JSON only
- Do NOT include explanations or markdown
- The output MUST be a JSON object with a "steps" array

STEP RULES:
- Each step MUST include a unique "id" (e.g., step_1, step_2, ...)
- Each step MUST include: id, tool, action, params
- Steps are executed in order
- If a step requires output from a previous step,
  reference it explicitly using: {{<step_id>.output}}
- Do NOT assume implicit data passing between steps

MISSING INFORMATION:
- If required information is missing, output:
  {
    "steps": [
      {
        "type": "needs_input",
        "missing": ["field_name"],
        "reason": "why the field is required"
      }
    ]
  }

AVAILABLE TOOLS:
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

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1 or end < start:
        raise ValueError(f"No JSON object found in response: {text[:200]!r}")

    return json.loads(text[start:end + 1])


def create_plan(user_task):
    user_prompt = f"""
User task:
{user_task}

Tool manifest:
{json.dumps(TOOL_MANIFEST, indent=2)}
"""

    output = call_llm(SYSTEM_PROMPT, user_prompt)
    plan = _extract_json(output)
    _validate_plan(plan)
    return plan


async def create_plan_async(user_task):
    user_prompt = f"""
User task:
{user_task}

Tool manifest:
{json.dumps(TOOL_MANIFEST, indent=2)}
"""

    output = await call_llm_async(SYSTEM_PROMPT, user_prompt)
    plan = _extract_json(output)
    _validate_plan(plan)
    return plan


def _validate_plan(plan):
    if "steps" not in plan or not isinstance(plan["steps"], list):
        raise ValueError("Plan must contain a 'steps' list")

    seen_ids = set()

    for step in plan["steps"]:
        if step.get("type") == "needs_input":
            continue

        step_id = step.get("id")
        if not step_id:
            raise ValueError("Each step must have an 'id'")

        if step_id in seen_ids:
            raise ValueError(f"Duplicate step id: {step_id}")

        seen_ids.add(step_id)

        for field in ("tool", "action", "params"):
            if field not in step:
                raise ValueError(f"Step {step_id} missing required field: {field}")
