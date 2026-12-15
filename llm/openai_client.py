from openai import BadRequestError, OpenAI

from llm.base import LLMClient


class OpenAICompatibleLLM(LLMClient):
    """Настоящий мозг: любой API в формате OpenAI (OpenAI, DeepSeek, Groq, Ollama и другие)."""

    def __init__(self, api_key, base_url, model, temperature, max_tokens):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

    def complete(self, messages: list[dict]) -> str:
        params = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        # Новые модели иногда отвергают старые параметры. Если API жалуется,
        # подстраиваемся и пробуем ещё раз (не больше трёх попыток).
        for _ in range(3):
            try:
                response = self.client.chat.completions.create(**params)
                return response.choices[0].message.content
            except BadRequestError as e:
                text = str(e)
                if "max_completion_tokens" in text and "max_tokens" in params:
                    # модель требует новое имя параметра
                    params["max_completion_tokens"] = params.pop("max_tokens")
                elif "temperature" in text and "temperature" in params:
                    # модель не принимает свою температуру: убираем параметр
                    params.pop("temperature")
                else:
                    raise
        raise RuntimeError("Не удалось подобрать параметры запроса к модели")