from abc import ABC, abstractmethod


class LLMClient(ABC):
    """Общий интерфейс «мозга».

    Любой мозг (заглушка, OpenAI, DeepSeek, Claude...) обязан уметь одно:
    принять список сообщений и вернуть текст ответа.
    """

    @abstractmethod
    def complete(self, messages: list[dict]) -> str:
        ...