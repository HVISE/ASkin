"""Загрузка персонажа Luxi/Lux и сбор системного промпта с характером и волей."""

from config import persona_luxi, persona_lux
from core.profile import CharacterProfile
from soul.state import EmotionalState


def build_system_prompt(state: EmotionalState, user_profile, profile: CharacterProfile) -> str:
    """Собирает системный промпт с учётом выбранного персонажа и уровня доверия."""
    if profile.name == "Luxi":
        return persona_luxi.build_system_prompt(state, user_profile, profile)
    else:
        return persona_lux.build_system_prompt(state, user_profile, profile)
