"""Выбор и сохранение персонажа Luxi/Lux при первом запуске с уровнем доступа."""

import json
from pathlib import Path
from dataclasses import dataclass, asdict


@dataclass
class CharacterProfile:
    """Профиль персонажа: имя, пол, местоимения и уровень доступа к ПК."""
    name: str
    gender: str  # "female" или "male"
    pronouns: dict  # {"subject": "она"/"он", "object": "её"/"его"}
    access_level: int = 0  # 0: чат, 1: безопасные программы, 2: расширенный доступ


def choose_character() -> CharacterProfile:
    """Интерактивный выбор персонажа и уровня доступа при первом запуске."""
    print("\n" + "=" * 50)
    print("НАСТРОЙКА AIsoul - ПЕРСОНАЖ")
    print("=" * 50)
    print("Выбери персонажа:")
    print("1) Luxi  (женский, она)")
    print("2) Lux   (мужской, он)")
    
    while True:
        choice = input("\nТвой выбор (1 или 2): ").strip()
        if choice == "1":
            name = "Luxi"
            gender = "female"
            pronouns = {"subject": "она", "object": "её"}
            break
        elif choice == "2":
            name = "Lux"
            gender = "male"
            pronouns = {"subject": "он", "object": "его"}
            break
        print("Введи 1 или 2")

    print("\n" + "=" * 50)
    print("НАСТРОЙКА AIsoul - УРОВЕНЬ ДОСТУПА")
    print("=" * 50)
    print("Выбери уровень доступа к твоему ПК:")
    print("L0 - Только чат (без действий)")
    print("L1 - Безопасные программы (Калькулятор, Блокнот, ссылки) по /yes")
    print("L2 - Расширенный доступ к рабочей папке по /yes")
    print("(Безопасность: никаких удалений, сетевых запросов без подтверждения)")
    
    while True:
        level = input("\nТвой выбор (0, 1 или 2): ").strip()
        if level in ("0", "1", "2"):
            access_level = int(level)
            break
        print("Введи 0, 1 или 2")

    print("\n" + "=" * 50)
    print(f"Готово! Выбран: {name} (Уровень: L{access_level})")
    print("=" * 50 + "\n")

    return CharacterProfile(
        name=name,
        gender=gender,
        pronouns=pronouns,
        access_level=access_level
    )


def load_profile(path: str = "profile.json") -> CharacterProfile | None:
    """Загружает сохранённый профиль. Возвращает None если не найден."""
    file = Path(path)
    if not file.exists():
        return None
    try:
        data = json.loads(file.read_text(encoding="utf-8"))
        return CharacterProfile(**data)
    except (json.JSONDecodeError, TypeError):
        return None


def save_profile(profile: CharacterProfile, path: str = "profile.json"):
    """Сохраняет профиль в JSON."""
    data = asdict(profile)
    Path(path).write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
