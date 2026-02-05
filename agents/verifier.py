import json
from llm.client import call_llm, call_llm_async

SYSTEM_PROMPT = """
You are a Verifier Agent.

Given:
- Original user task
- Execution result

Rules:
- If status is success, produce a clear user-facing response
- If status is error, explain politely
- Do NOT mention tools, agents, or internals
- Keep response concise
"""


def verify(task, execution_result):
    user_prompt = f"""
User task:
{task}

Execution result:
{json.dumps(execution_result)}
"""
    return call_llm(SYSTEM_PROMPT, user_prompt)


async def verify_async(task, execution_result):
    user_prompt = f"""
User task:
{task}

Execution result:
{json.dumps(execution_result)}
"""
    return await call_llm_async(SYSTEM_PROMPT, user_prompt)
