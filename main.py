"""Запуск AIsoul с выбором персонажа и уровнем доступа при первом запуске."""

from core.agent import ASkinAgent
from core.profile import load_profile, save_profile, choose_character
from core.tui import run_tui
from senses.reader import read_snapshot
from soul.initiative import Event, InitiativePolicy


def main():
    # Проверка: первый запуск?
    profile = load_profile()
    if profile is None:
        print("\n" + "=" * 50)
        print("ПЕРВЫЙ ЗАПУСК AIsoul")
        print("=" * 50)
        print("Это цифровая энграмма с характером и волей.")
        print("Давай настроим персонажа.\n")
        
        profile = choose_character()
        save_profile(profile)
        print(f"\n[Сохранено: {profile.name}, уровень доступа L{profile.access_level}]\n")

    # Создание агента с выбранным профилем
    agent = ASkinAgent(profile=profile)

    print(f"Wild ASkin v0.5 ({profile.name}, Уровень: L{profile.access_level}) запущен.")
    print("Запуск TUI интерфейса...")
    print("Команды в интерфейсе: /state, /exit, /pause, /resume, /senses, /poke")

    # Запуск TUI (без Heartbeat - в TUI обновления через UI)
    run_tui(agent, profile)


if __name__ == "__main__":
    main()
