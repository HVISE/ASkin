from llm.base import LLMClient


class MockLLM(LLMClient):
    """Мозг-заглушка: повторяет последнее сообщение пользователя."""

    def complete(self, messages: list[dict]) -> str:
        last_user = ""
        for m in reversed(messages):
            if m["role"] == "user":
                last_user = m["content"]
                break

        # Если это «событие» (агент пишет первым), отвечаем заглушкой про повод
        if last_user.startswith("[событие]"):
            first_line = last_user.splitlines()[0].replace("[событие]", "").strip()
            return f"[mock] Я сам решил написать. Повод: {first_line}"

        return f"[mock] Ты сказал: {last_user}"