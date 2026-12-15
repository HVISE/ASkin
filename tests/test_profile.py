"""Тесты profile.py: выбор и сохранение персонажа Luxi/Lux."""

import json
import tempfile
from pathlib import Path

from core.profile import CharacterProfile, choose_character, load_profile, save_profile


def test_character_profile_dataclass():
    """Проверка структуры dataclass."""
    profile = CharacterProfile(name="Luxi", gender="female", pronouns={"subject": "она", "object": "её"})
    assert profile.name == "Luxi"
    assert profile.gender == "female"
    assert profile.pronouns == {"subject": "она", "object": "её"}


def test_save_and_load():
    """Сохранение и загрузка профиля в файл."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        path = f.name

    try:
        profile = CharacterProfile(name="Luxi", gender="female", pronouns={"subject": "она", "object": "её"})
        save_profile(profile, path)

        loaded = load_profile(path)
        assert loaded.name == "Luxi"
        assert loaded.gender == "female"
        assert loaded.pronouns == {"subject": "она", "object": "её"}
    finally:
        Path(path).unlink(missing_ok=True)


def test_load_nonexistent():
    """Загрузка несуществующего файла возвращает None."""
    result = load_profile("nonexistent_profile.json")
    assert result is None


def test_load_invalid_json():
    """Битый JSON файл возвращает None."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        f.write('"{bad json}')
        path = f.name

    try:
        result = load_profile(path)
        assert result is None
    finally:
        Path(path).unlink(missing_ok=True)


def test_profile_with_lux():
    """Профиль Lux (мужской)."""
    profile = CharacterProfile(name="Lux", gender="male", pronouns={"subject": "он", "object": "его"})
    assert profile.name == "Lux"
    assert profile.pronouns == {"subject": "он", "object": "его"}
