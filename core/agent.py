from openai import OpenAI
from config.settings import settings
from config.prompts import SYSTEM_PROMPT
from memory.store import Memory


class ASkinAgent:
    def __init__(self):
        if settings.API_KEY:
            self.client = OpenAI(
                api_key=settings.API_KEY,
                base_url=settings.BASE_URL,
            )
        else:
            self.client = None  # режим без API (mock)

        self.memory = Memory(limit=settings.HISTORY_LIMIT)
        self.memory.load()
        if not self.memory.messages:
            self.memory.add("system", SYSTEM_PROMPT)

    def respond(self, user_input: str) -> str:
        self.memory.add("user", user_input)

        if self.client is None:
            answer = f"[mock] Ты сказал: {user_input}"
        else:
            response = self.client.chat.completions.create(
                model=settings.MODEL,
                messages=self.memory.get_all(),
                temperature=settings.TEMPERATURE,
                max_tokens=settings.MAX_TOKENS,
            )
            answer = response.choices[0].message.content

        self.memory.add("assistant", answer)
        self.memory.save()
        return answer