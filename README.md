# AI Customer Support Chatbot

A small Python starter project for an AI-powered customer support chatbot.

## Current status

The project exposes a FastAPI chat endpoint backed by Gemini. The configured
command-line entry point also prints a greeting.

## Project layout

- `src/ai_customer_support_chatbot/__init__.py` contains the configured command
  entry point.
- `src/ai_customer_support_chatbot/app/core/config.py` loads and validates the
  Gemini API key from `.env`.
- `src/ai_customer_support_chatbot/app/services/llm_service.py` creates the
  asynchronous OpenAI-compatible client configured to send requests to Gemini.
- `src/ai_customer_support_chatbot/app/main.py` configures the FastAPI
  application.
- `src/ai_customer_support_chatbot/app/routes/chat.py` exposes `POST /api/chat`.
- `src/ai_customer_support_chatbot/app/schemas/chat.py` defines the request
  model.

## Setup

Install [uv](https://docs.astral.sh/uv/) and use Python 3.13 or newer. From the
project root, sync the project environment:

```powershell
uv sync
```

To configure Gemini, copy `.env.example` to `.env` and replace the placeholder
with your Gemini API key:

```powershell
Copy-Item .env.example .env
```

Keep `.env` private; it is excluded by `.gitignore`. The greeting command does
not need an API key. The API and Gemini sample command require `GEMINI_API_KEY`
and use your Gemini API quota.

## Run

Start the API from the project root:

```powershell
uv run uvicorn ai_customer_support_chatbot.app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`, choose `POST /api/chat`, and send a request
such as:

```json
{
  "message": "How can I request a refund?"
}
```

To run the greeting command instead:

```powershell
uv run ai-customer-support-chatbot
```

Expected output:

```text
Hello from ai-customer-support-chatbot!
```

To send a sample request to Gemini and print its response:

```powershell
uv run python -m ai_customer_support_chatbot.app.services.llm_service
```

The sample request also uses your Gemini API quota.
