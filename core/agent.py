import threading

from config.settings import settings
from llm.mock import MockLLM
from llm.openai_client import OpenAICompatibleLLM
from memory.store import Memory
from soul.appraisal import appraise
from soul.persona import build_system_prompt
from soul.state import EmotionalState
from soul.user_model import UserModel


def make_brain():
    """Выбирает «мозг»: настоящий, если есть ключ, иначе заглушку."""
    if settings.API_KEY:
        return OpenAICompatibleLLM(
            api_key=settings.API_KEY,
            base_url=settings.BASE_URL,
            model=settings.MODEL,
            temperature=settings.TEMPERATURE,
            max_tokens=settings.MAX_TOKENS,
        )
    return MockLLM()


class ASkinAgent:
    def __init__(self, brain=None):
        self.brain = brain or make_brain()
        self.state = EmotionalState()
        self.user = UserModel()
        self.memory = Memory(limit=settings.HISTORY_LIMIT)
        self.memory.load()
        self.state.load()
        # Замок: пока одна часть программы работает с памятью, другая ждёт
        self._lock = threading.Lock()

    def respond(self, user_input: str) -> str:
        with self._lock:
            # 1. Восприятие
            deltas, observed_mood = appraise(user_input)
            self.state.apply(deltas)
            self.user.update(observed_mood)

            # 2. Системный промпт под текущее состояние
            self.memory.set_system(build_system_prompt(self.state, self.user))

            # 3. Память и мозг
            self.memory.add("user", user_input)
            try:
                answer = self.brain.complete(self.memory.get_all())
            except Exception:
                self.memory.messages.pop()  # убираем вопрос, на который нет ответа
                raise
            self.memory.add("assistant", answer)

            # 4. Остывание и сохранение
            self.state.decay()
            self.memory.save()
            self.state.save()
            return answer

    def initiate(self, event):
        """Агент пишет первым. Возвращает текст или None, если лучше промолчать."""
        with self._lock:
            self.memory.set_system(build_system_prompt(self.state, self.user))
            note = (
                f"[событие] {event.description}\n"
                "Напиши первым ОДНО короткое сообщение (1-2 предложения) в своём характере "
                "и согласно текущему состоянию. Не упоминай датчики и «события». "
                "Если сейчас лучше промолчать, ответь ровно: SKIP"
            )
            messages = self.memory.get_all() + [{"role": "user", "content": note}]
            answer = (self.brain.complete(messages) or "").strip()
            if not answer or answer == "SKIP":
                return None
            self.memory.add("assistant", answer)
            self.memory.save()
            return answer

    def status(self) -> str:
        return f"{self.state.describe()} | собеседник: {self.user.describe()}"