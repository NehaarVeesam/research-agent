"""Send chat completion requests to Qwen."""

import os
from pathlib import Path

import requests
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")
BASE_URL = os.environ["QWEN_BASE_URL"].rstrip("/")
MODEL = os.environ["QWEN_MODEL"]
API_KEY = os.getenv("QWEN_API_KEY", "")


def call_model(messages: list[dict], tools: list[dict]) -> dict:
    """Send messages to Qwen and return its first reply with finish reason and usage."""
    headers = {"Content-Type": "application/json"}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"

    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0,
        "max_tokens": 4096,
        "chat_template_kwargs": {"enable_thinking": False},
    }

    if tools:
        payload["tools"] = tools
        payload["tool_choice"] = "auto"

    if not tools:
        payload["response_format"] = {"type": "json_object"}

    response = requests.post(
        f"{BASE_URL}/chat/completions",
        headers=headers,
        json=payload,
        timeout=600,
    )

    response.raise_for_status()

    choice = response.json()["choices"][0]
    return {**choice["message"], "finish_reason": choice.get("finish_reason"),
            "usage": response.json().get("usage")}
