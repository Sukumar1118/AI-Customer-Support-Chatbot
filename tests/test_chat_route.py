import importlib
import os
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException
from openai import InternalServerError, RateLimitError

with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
    from ai_customer_support_chatbot.app.schemas.chat import ChatRequest
    from ai_customer_support_chatbot.app.routes.chat import chat
    from ai_customer_support_chatbot.app.services import llm_service


class ChatRouteTests(IsolatedAsyncioTestCase):
    def setUp(self):
        self.request = ChatRequest(message="How do I request a refund?")

    def test_importing_service_does_not_call_gemini(self):
        original_client = llm_service.client
        original_async_openai = llm_service.AsyncOpenAI
        try:
            with patch("openai.AsyncOpenAI") as openai_factory:
                importlib.reload(llm_service)
                openai_factory.return_value.chat.completions.create.assert_not_called()
        finally:
            llm_service.AsyncOpenAI = original_async_openai
            llm_service.client = original_client

    async def test_service_awaits_the_gemini_request(self):
        response = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="Here is the answer."))]
        )
        with patch.object(
            llm_service.client.chat.completions,
            "create",
            new_callable=AsyncMock,
            return_value=response,
        ) as create:
            answer = await llm_service.generate_answer(self.request.message)

        create.assert_awaited_once()
        self.assertEqual(answer, "Here is the answer.")

    async def test_sends_the_submitted_message_to_the_llm(self):
        with patch(
            "ai_customer_support_chatbot.app.routes.chat.generate_answer",
            new_callable=AsyncMock,
            return_value="Here is the answer.",
        ) as generate_answer:
            response = await chat(self.request)

        generate_answer.assert_awaited_once_with(self.request.message)
        self.assertEqual(response, {"answer": "Here is the answer."})

    @staticmethod
    def upstream_error(error_type, status_code):
        request = SimpleNamespace(headers={})
        response = SimpleNamespace(
            status_code=status_code,
            request=request,
            headers={},
            history=[],
            next_request=None,
        )
        return error_type("Upstream error", response=response, body=None)

    async def test_returns_too_many_requests_for_upstream_429(self):
        with patch(
            "ai_customer_support_chatbot.app.routes.chat.generate_answer",
            new_callable=AsyncMock,
            side_effect=self.upstream_error(RateLimitError, 429),
        ):
            with self.assertRaises(HTTPException) as raised:
                await chat(self.request)

        self.assertEqual(raised.exception.status_code, 429)
        self.assertIn("Gemini request limit reached", raised.exception.detail)

    async def test_returns_service_unavailable_for_upstream_503(self):
        with patch(
            "ai_customer_support_chatbot.app.routes.chat.generate_answer",
            new_callable=AsyncMock,
            side_effect=self.upstream_error(InternalServerError, 503),
        ):
            with self.assertRaises(HTTPException) as raised:
                await chat(self.request)

        self.assertEqual(raised.exception.status_code, 503)
        self.assertEqual(
            raised.exception.detail,
            "The AI service is temporarily unavailable. Please try again later.",
        )

    async def test_does_not_mask_other_upstream_server_errors(self):
        with patch(
            "ai_customer_support_chatbot.app.routes.chat.generate_answer",
            new_callable=AsyncMock,
            side_effect=self.upstream_error(InternalServerError, 500),
        ):
            with self.assertRaises(InternalServerError):
                await chat(self.request)
