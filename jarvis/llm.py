"""OpenAI LLM wrapper — takes user text, returns either a tool call or a spoken reply.

Uses OpenAI's chat completions API with function calling. The tool schemas
come from jarvis.dispatcher.TOOL_SCHEMAS.
"""
# Роутинг команд через OpenAI API
import json
import os
from dataclasses import dataclass

from openai import OpenAI

import config
from jarvis.dispatcher import TOOL_SCHEMAS


@dataclass
class LLMResult:
    # Результат вызова LLM
    tool_name: str | None      # если модель выбрала скилл
    tool_args: dict | None
    text: str | None           # если просто ответ текстом


class LLM:
    def __init__(self):
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            # Ключ обязателен — иначе крах
            raise RuntimeError("OPENAI_API_KEY not set. Copy .env.example -> .env")
        self.client = OpenAI(api_key=api_key)
        # OpenAI ожидает schemas обёрнутыми в {"type": "function", "function": {...}}
        self.tools = [{"type": "function", "function": s} for s in TOOL_SCHEMAS]

    def call(self, user_text: str, lang: str = "en") -> LLMResult:
        """Send user_text to OpenAI. Return the tool call (or plain text)."""
        # Явно указываем язык — иначе модель может ответить не на том языке
        lang_name = {"en": "English", "ru": "Russian"}.get(lang, "English")
        system_msg = (
            f"{config.LLM_SYSTEM_PROMPT}\n\n"
            f"The user is speaking in {lang_name}. "
            f"Any text response you generate MUST be in {lang_name}."
        )
        resp = self.client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_text},
            ],
            tools=self.tools,
            tool_choice="auto",
            temperature=0.2,       # детерминированнее
        )
        msg = resp.choices[0].message

        # Ищем tool call в ответе
        if msg.tool_calls:
            tc = msg.tool_calls[0]
            return LLMResult(
                tool_name=tc.function.name,
                tool_args=json.loads(tc.function.arguments or "{}"),
                text=None,
            )

        # Нет вызова — просто текст
        text = (msg.content or "").strip()
        return LLMResult(tool_name=None, tool_args=None,
                         text=text or "I didn't understand.")
