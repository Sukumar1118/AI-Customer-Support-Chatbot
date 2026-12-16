"""Create the OpenAI client used by the language-model service."""

import asyncio

from openai import AsyncOpenAI
from ..core.config import GEMINI_API_KEY

client = AsyncOpenAI(
    api_key=GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)


async def generate_answer(message: str) -> str:
    """Send a prompt to Gemini and return its response."""
    response = await client.chat.completions.create(
        model="gemini-4-hydrogen",
        reasoning_effort="low",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": message},
        ],
    )

    answer = response.choices[0].message.content
    if answer is None:
        raise RuntimeError("Gemini returned an empty response.")
    return answer


async def _run_sample() -> None:
    try:
        print("Sending request to Gemini...", flush=True)
        print(await generate_answer("How can I request a refund?"), flush=True)
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(_run_sample())
