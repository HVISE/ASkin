from core.agent import ASkinAgent
from core.heartbeat import Heartbeat
from senses.reader import read_snapshot
from soul.initiative import Event, InitiativePolicy


def show_message(text: str):
    """Показывает сообщение, которое агент написал сам, и возвращает приглашение «Вы:»."""
    print(f"\nASkin: {text}\nВы: ", end="", flush=True)


def main():
    agent = ASkinAgent()
    heart = Heartbeat(agent, InitiativePolicy(), deliver=show_message, interval=15)
    heart.start()

    print("Wild ASkin v0.3 запущен.")
    print("Команды: exit, /state, /senses (что я ощущаю), /pause, /resume, /poke (написать первой)\n")

    while True:
        user_input = input("Вы: ")
        cmd = user_input.strip().lower()

        if cmd in ("exit", "quit", "выход"):
            print("ASkin: До связи.")
            heart.stop()
            break
        if cmd == "/state":
            print(f"   [{agent.status()}]")
            continue
        if cmd == "/senses":
            print(f"   [{read_snapshot().describe()}]")
            continue
        if cmd == "/pause":
            heart.paused.set()
            print("   [пульс на паузе: датчики не читаются, сама писать не буду]")
            continue
        if cmd == "/resume":
            heart.paused.clear()
            print("   [пульс запущен]")
            continue
        if cmd == "/poke":
            try:
                text = agent.initiate(Event("test", "Проверка: ты решила написать первой."))
            except Exception as e:
                print(f"ASkin: [ошибка API] {e}")
                continue
            print(f"ASkin: {text}" if text else "ASkin: (промолчала)")
            continue

        try:
            response = agent.respond(user_input)
        except Exception as e:
            print(f"ASkin: [ошибка API] {e}")
            continue
        print(f"ASkin: {response}")
        print(f"   [{agent.status()}]")


if __name__ == "__main__":
    main()
