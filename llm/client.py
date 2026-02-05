import os
import asyncio
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))


def call_llm(system_prompt, user_prompt):
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=system_prompt,
    )
    response = model.generate_content(
        user_prompt,
        generation_config={"temperature": 0},
    )
    text = getattr(response, "text", None)
    if text is None or not text.strip():
        try:
            if response.candidates:
                part = response.candidates[0].content.parts[0]
                text = getattr(part, "text", "") or ""
        except (IndexError, AttributeError):
            text = ""
    if not (text and text.strip()):
        raise ValueError("LLM returned empty or blocked response")
    return text.strip()


async def call_llm_async(system_prompt, user_prompt):
    return await asyncio.to_thread(call_llm, system_prompt, user_prompt)
