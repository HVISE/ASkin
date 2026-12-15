import threading
import time

from senses.reader import read_snapshot


class Heartbeat(threading.Thread):
    """«Пульс»: фоновый поток, который раз в interval секунд оглядывается вокруг
    и, если есть повод, заставляет агента написать первым."""

    def __init__(self, agent, policy, deliver, interval: float = 15, reader=read_snapshot, app=None):
        super().__init__(daemon=True)  # daemon: поток умирает вместе с программой
        self.agent = agent
        self.policy = policy
        self.deliver = deliver         # функция, которая показывает сообщение пользователю
        self.interval = interval
        self.reader = reader           # откуда брать снимок (в тестах подменяется)
        self.paused = threading.Event()  # если установлен, пульс на паузе
        self._stop_flag = threading.Event()
        self.app = app                  # TUI app для call_from_thread (опционально)

    def stop(self):
        self._stop_flag.set()

    def tick(self):
        """Один удар пульса: посмотреть, решить, при необходимости заговорить."""
        snap = self.reader()
        now = time.time()
        event = self.policy.decide(snap, self.agent.state, now)
        if event is None:
            return
        self.policy.mark_spoken(now)  # отмечаем сразу, чтобы при ошибке не повторять каждые секунды
        message = self.agent.initiate(event)
        if message:
            # Если есть app (TUI), используем call_from_thread для потокобезопасности
            if self.app and hasattr(self.app, 'call_from_thread'):
                self.app.call_from_thread(self.deliver, message)
            else:
                self.deliver(message)

    def run(self):
        # wait() ждёт interval секунд и сразу выходит, если вызвали stop()
        while not self._stop_flag.wait(self.interval):
            if self.paused.is_set():
                continue
            try:
                self.tick()
            except Exception as e:
                if self.app and hasattr(self.app, 'call_from_thread'):
                    self.app.call_from_thread(self.deliver, f"[ошибка] {e}")
                else:
                    print(f"\n[пульс: ошибка] {e}")
