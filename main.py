from core.agent import ASkinAgent


def main():
    agent = ASkinAgent()
    print("Wild ASkin v0.1 запущен. Введите 'exit' для выхода.\n")
    while True:
        user_input = input("Вы: ")
        if user_input.lower() in ("exit", "quit", "выход"):
            print("ASkin: До связи.")
            break
        try:
            response = agent.respond(user_input)
        except Exception as e:
            print(f"ASkin: [ошибка API] {e}")
            continue
        print(f"ASkin: {response}")


if __name__ == "__main__":
    main()
