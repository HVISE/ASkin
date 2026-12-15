"""Тесты soul/user_model.py: профиль пользователя."""

from pathlib import Path
from soul.user_model import UserProfile


def test_user_profile_save_and_load():
    """Сохранение и загрузка профиля."""
    path = "test_profile_temp.json"
    try:
        profile = UserProfile()
        profile.observations.messages_count = 5
        profile.favorites["music"] = "cyberpunk"
        profile.save(path)

        loaded = UserProfile()
        loaded.load(path)
        assert loaded.observations.messages_count == 5
        assert loaded.favorites.get("music") == "cyberpunk"
    finally:
        Path(path).unlink(missing_ok=True)


def test_user_profile_trust_adjustment():
    """Регулировка уровня доверия."""
    path = "test_profile_temp.json"
    try:
        profile = UserProfile()
        # Сброс доверия для теста
        profile.observations.trust_level = 0.3
        profile.save(path)
        
        profile.load(path)  # перечитать
        original = profile.get_trust_level()
        assert original == 0.3
        
        profile.adjust_trust(0.2)
        assert profile.get_trust_level() == 0.5
        
        profile.adjust_trust(-0.5)
        assert profile.get_trust_level() == 0.0  # не может быть меньше 0
    finally:
        Path(path).unlink(missing_ok=True)


def test_user_profile_memory():
    """Добавление и хранение ключевых моментов."""
    path = "test_profile_temp.json"
    try:
        profile = UserProfile()
        profile.add_memory("favorite_color", "синий", "разговор о дизайне")
        assert len(profile.memory) >= 1
        assert profile.memory[-1]["key"] == "favorite_color"
        assert profile.memory[-1]["value"] == "синий"
    finally:
        Path(path).unlink(missing_ok=True)


def test_user_profile_trust_level_range():
    """Уровень доверия в диапазоне 0-1."""
    path = "test_profile_temp.json"
    try:
        profile = UserProfile()
        profile.observations.trust_level = 0.3
        profile.save(path)
        
        profile.load(path)
        profile.adjust_trust(-1.0)
        assert profile.get_trust_level() == 0.0
        profile.adjust_trust(2.0)
        assert profile.get_trust_level() == 1.0
    finally:
        Path(path).unlink(missing_ok=True)


def test_user_profile_update():
    """Обновление профиля при получении сообщения."""
    path = "test_profile_temp.json"
    try:
        profile = UserProfile()
        profile.update("Привет, как дела?", 0.5)
        assert profile.observations.messages_count >= 1
        assert len(profile.observations.mood_history) >= 1
    finally:
        Path(path).unlink(missing_ok=True)


def test_user_profile_describe():
    """Описание пользователя для промпта."""
    path = "test_profile_temp.json"
    try:
        profile = UserProfile()
        desc = profile.describe()
        assert "общение" in desc
        assert "стиль" in desc
    finally:
        Path(path).unlink(missing_ok=True)
