import json
from pathlib import Path


class Memory:
    def __init__(self, limit: int = 10):
        self.limit = limit
        self.messages: list[dict] = []

    def add(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})
        if len(self.messages) > self.limit + 1:
            self.messages = [self.messages[0]] + self.messages[-self.limit:]

    def set_system(self, content: str):
        """Заменяет системное сообщение (первое в списке) или создаёт его."""
        if self.messages and self.messages[0]["role"] == "system":
            self.messages[0]["content"] = content
        else:
            self.messages.insert(0, {"role": "system", "content": content})

    def get_all(self) -> list[dict]:
        return self.messages

    def save(self, path: str = "memory.json"):
        Path(path).write_text(
            json.dumps(self.messages, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load(self, path: str = "memory.json"):
        file = Path(path)
        if file.exists():
            try:
                self.messages = json.loads(file.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                self.messages = []  # файл пустой или битый, начинаем заново