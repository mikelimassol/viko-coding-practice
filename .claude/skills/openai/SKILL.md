---
name: openai
description: Use this to write code to call an LLM using LiteLLM against any OpenAI-compatible provider (OpenAI, OpenRouter) configured by LLM_BASE_URL, LLM_MODEL and LLM_API_KEY, including Structured Outputs
---

# Calling an LLM via an OpenAI-compatible provider

These instructions allow you to write code to call an LLM using LiteLLM against any OpenAI-compatible endpoint, such as OpenAI directly or OpenRouter. The provider is chosen only by server-side environment variables.

## Setup

The root `.env` holds these variables; `.env.example` has the placeholders. In Docker, compose passes them to the app. Never hard-code a key, URL or model.

| Variable | Example | Notes |
|---|---|---|
| `LLM_BASE_URL` | `https://api.openai.com/v1`, `https://openrouter.ai/api/v1` | Must include `/v1` |
| `LLM_MODEL` | `gpt-6-luna` (OpenAI), `openai/gpt-6-luna` (OpenRouter) | The provider's own model name, without LiteLLM's routing prefix |
| `LLM_API_KEY` | | Empty means the AI tutor is disabled. The rest of the app must keep working. |

The uv project must include litellm and pydantic.
`uv add litellm pydantic`

## Code snippets

Every call goes through one boundary function (`services.tutor._complete`), so tests can stub it. No test calls a real provider. LiteLLM needs the `openai/` prefix to route the call to an OpenAI-compatible endpoint; the code adds it, and it never goes in `.env`.

### Settings

```python
import os

LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1")
LLM_MODEL = os.environ.get("LLM_MODEL", "gpt-6-luna")
LLM_API_KEY = os.environ.get("LLM_API_KEY", "")
TUTOR_ENABLED = bool(LLM_API_KEY)
```

### Code to call the LLM for a text response

```python
from litellm import completion

response = completion(
    model=f"openai/{LLM_MODEL}",
    api_base=LLM_BASE_URL,
    api_key=LLM_API_KEY,
    messages=messages,
    reasoning_effort="low",
)
result = response.choices[0].message.content
```

### Code to call the LLM for a Structured Outputs response

The provider and model must support Structured Outputs. Check before relying on it with an OpenRouter model.

```python
response = completion(
    model=f"openai/{LLM_MODEL}",
    api_base=LLM_BASE_URL,
    api_key=LLM_API_KEY,
    messages=messages,
    response_format=MyBaseModelSubclass,
    reasoning_effort="low",
)
result = response.choices[0].message.content
result_as_object = MyBaseModelSubclass.model_validate_json(result)
```

## Rules for this app

- Messages contain only the problem statement, the user's current code, the latest sample-test results and the tutor conversation. Hidden test cases, the hidden summary and `solution.py` never go into a request (PLAN.md §2.8).
- Map a missing key to 503 and a provider error to 502 in the route.
