from fastapi import APIRouter, HTTPException
from openai import InternalServerError, RateLimitError
from ..schemas.chat import ChatRequest
from ..services.llm_service import generate_answer

router = APIRouter()


@router.post("/chat")
async def chat(request: ChatRequest):
    try:
        answer = await generate_answer(request.message)
    except RateLimitError as exc:
        raise HTTPException(
            status_code=429,
            detail=(
                "Gemini request limit reached. Check your project's rate limits "
                "in Google AI Studio and retry after the limit resets."
            ),
        ) from exc
    except InternalServerError as exc:
        if exc.status_code != 503:
            raise
        raise HTTPException(
            status_code=503,
            detail="The AI service is temporarily unavailable. Please try again later.",
        ) from exc
    return {"answer": answer}
