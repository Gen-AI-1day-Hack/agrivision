import asyncio
import json
import os
from datetime import datetime

from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

APP_NAME = "agrivision_chat_app"


class ChatAgent:
    def __init__(self) -> None:
        self.session_service = InMemorySessionService()
        self.agent = LlmAgent(
            model="gemini-2.0-flash",
            name="agrivision_chat_agent",
            description="Agronomy assistant that answers farmers' questions about crops, diseases, and treatments.",
            instruction=(
                "You are a helpful agricultural advisor for Indian farmers. "
                "Remember the full conversation context within the current session. "
                "Provide clear, practical answers about crop health, diseases, and treatments. "
                "Avoid markdown; respond in plain text."
            ),
        )
        self.runner = Runner(
            agent=self.agent,
            app_name=APP_NAME,
            session_service=self.session_service,
        )
        self.history_dir = os.path.join("history", "chats")
        os.makedirs(self.history_dir, exist_ok=True)

    async def _ask_async(self, user_id: str, session_id: str, message: str, context=None) -> str:
        session = self.session_service.get_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id,
        )
        if session is None:
            session = self.session_service.create_session(
                app_name=APP_NAME,
                user_id=user_id,
                session_id=session_id,
            )

        full_message = message
        if context is not None:
            try:
                context_str = json.dumps(context, ensure_ascii=False, indent=2)
            except TypeError:
                context_str = str(context)
            full_message = (
                "Use the following crop diagnosis context from the image analysis when answering the user's question. "
                "If the user asks follow-up questions, rely on both this context and the chat history.\n\n"
                f"Context:\n{context_str}\n\n"
                f"User question: {message}"
            )

        user_content = types.Content(
            role="user",
            parts=[types.Part(text=full_message)],
        )

        final_response = ""
        async for event in self.runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=user_content,
        ):
            if event.is_final_response() and event.content and event.content.parts:
                final_response = event.content.parts[0].text or ""

        if not final_response:
            final_response = "I could not generate a response right now. Please try again."

        return final_response

    def send_message(self, user_id: str, session_id: str, message: str, context=None) -> str:
        self._append_history(session_id, "user", message)
        reply = asyncio.run(
            self._ask_async(
                user_id=user_id,
                session_id=session_id,
                message=message,
                context=context,
            )
        )
        self._append_history(session_id, "assistant", reply)
        return reply

    def _append_history(self, session_id: str, role: str, text: str) -> None:
        path = os.path.join(self.history_dir, f"{session_id}.json")
        record = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "role": role,
            "text": text,
        }
        try:
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if not isinstance(data, list):
                    data = []
            else:
                data = []
            data.append(record)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
