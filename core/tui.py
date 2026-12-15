"""Киберпанк TUI-интерфейс для ASkin на базе Textual 8.2 (совместим с Python 3.14)."""

import random
from textual import work
from textual.app import App
from textual.containers import Horizontal, Vertical
from textual.widgets import Input, RichLog, Static

from core.heartbeat import Heartbeat
from senses.reader import read_snapshot
from soul.initiative import Event, InitiativePolicy


class NeuroVisor(Static):
    """Левая панель: живые глаза энграммы, красный Протокол взлома и статы."""

    def __init__(self, profile, agent, **kwargs):
        super().__init__(**kwargs)
        self.profile = profile
        self.agent = agent
        self.mode = "IDLE"  # IDLE, THINKING, GLITCH
        self.tick = 0
        self.upload_pct = 0

    def _get_eyes(self) -> str:
        if self.mode == "THINKING":
            return "[ @   @ ]" if self.tick % 2 == 0 else "[  @ @  ]"
        if self.mode == "GLITCH":
            return "[ #   ? ]" if self.tick % 2 == 0 else "[ ?   # ]"

        # Плавное моргание раз в ~3.6 сек (18 тиков по 0.2с)
        cycle = self.tick % 18
        if cycle == 16:
            return "[ v   v ]"
        if cycle == 17:
            return "[ -   - ]"

        mood = getattr(self.agent.state, "mood", 0.0)
        if mood > 0.35:
            return "[ ^   ^ ]"
        if mood < -0.25:
            return "[ u   u ]"
        return "[ o   o ]"

    def _render_breach_matrix(self) -> str:
        hex_pool = ["1C", "55", "BD", "E9", "7A", "FF", "09", "A4", "3F", "8D"]
        rows = []
        for _ in range(4):
            row_items = []
            for _ in range(5):
                code = random.choice(hex_pool)
                if random.random() < 0.35:
                    row_items.append(f"[bold #ffffff on #88001b]{code}[/]")
                else:
                    row_items.append(f"[#ff2a4a]{code}[/]")
            rows.append("  ".join(row_items))

        self.upload_pct = min(99, self.upload_pct + random.randint(4, 11))
        filled = self.upload_pct // 10
        bar = "#" * filled + "." * (10 - filled)
        matrix_text = "\n".join(rows)
        return (
            f"[bold #ff2a4a]BREACH PROTOCOL // DECRYPT[/]\n"
            f"{matrix_text}\n"
            f"[bold #ff2a4a]UPLOAD: [{bar}] {self.upload_pct}%[/]"
        )

    def _render_idle_signal(self) -> str:
        waves = [
            "── ── ── ── ── ──",
            "─═ ── ── ── ── ═─",
            "── ─═ ── ── ═─ ──",
            "── ── ─═ ═─ ── ──",
        ]
        wave = waves[self.tick % len(waves)]
        return (
            f"[#00f0ff]SIGNAL: STABLE[/]\n"
            f"[#00ff66]{wave}[/]\n"
            f"[dim #8892b0]NEURAL LINK ACTIVE[/]"
        )

    def refresh_view(self) -> None:
        self.tick += 1
        eyes = self._get_eyes()
        state = self.agent.state
        mood = getattr(state, "mood", 0.0)
        energy = getattr(state, "energy", 0.5)
        trust = getattr(state, "trust", 0.3)

        if self.mode == "THINKING":
            self.styles.border = ("heavy", "#ff2a4a")
            self.border_title = f" {self.profile.name.upper()} // BREACH "
            eye_block = f"[bold #ff2a4a]    {eyes}    [/]"
            middle_block = self._render_breach_matrix()
        else:
            self.styles.border = ("heavy", "#00f0ff")
            self.border_title = f" {self.profile.name.upper()} // {self.mode} "
            eye_block = f"[bold #00f0ff]    {eyes}    [/]"
            middle_block = self._render_idle_signal()

        stats_block = (
            f"[#00f0ff]MOOD:[/]   {mood:+.2f}\n"
            f"[#00ff66]ENERGY:[/] {energy:.2f}\n"
            f"[#ffe600]TRUST:[/]  {trust:.2f}\n"
            f"[#ff2a85]ACCESS:[/] L{self.profile.access_level}"
        )

        self.update(
            f"\n{eye_block}\n\n"
            f"{middle_block}\n\n"
            f"──────────────────────────\n"
            f"{stats_block}"
        )


class ASkinTUI(App):
    """Главное TUI-приложение ASkin."""

    CSS = """
    Screen {
        background: #05050a;
        layout: vertical;
    }

    #main-area {
        height: 1fr;
        width: 100%;
    }

    #visor-panel {
        width: 34;
        height: 100%;
        background: #080b18;
        border: heavy #00f0ff;
        padding: 0 1;
    }

    #chat-panel {
        width: 1fr;
        height: 100%;
        background: #080b18;
        border: heavy #ff2a85;
        padding: 0 1;
    }

    #bottom-bar {
        dock: bottom;
        height: auto;
        width: 100%;
    }

    #status-line {
        height: 1;
        width: 100%;
        background: #101528;
        color: #00f0ff;
        padding: 0 1;
    }

    Input, Input:focus {
        height: 3;
        width: 100%;
        color: #ffffff;
        background: #101528;
        border: tall #ffe600;
    }
    """

    def __init__(self, agent, profile=None):
        super().__init__()
        self.agent = agent
        self.profile = profile or agent.profile
        self.paused = False
        self._anim_timer = None
        self._policy = InitiativePolicy()
        self.heartbeat = Heartbeat(
            agent=self.agent,
            policy=self._policy,
            deliver=self._show_agent_message,
            interval=15,
            reader=read_snapshot,
            app=self,
        )

    def compose(self):
        with Horizontal(id="main-area"):
            yield NeuroVisor(self.profile, self.agent, id="visor-panel")
            yield RichLog(id="chat-panel", markup=True, wrap=True)
        with Vertical(id="bottom-bar"):
            yield Static("", id="status-line")
            yield Input(
                placeholder="Enter message or /state, /poke, /soulkiller, /senses, /exit...",
                id="user-input",
            )

    def on_mount(self):
        chat = self.query_one("#chat-panel", RichLog)
        chat.border_title = f" NEURAL LINK // {self.profile.name.upper()} ONLINE "
        chat.write(
            f"[bold #00f0ff]{self.profile.name} в сети.[/] "
            f"Уровень доступа: [bold #ffe600]L{self.profile.access_level}[/]. "
            f"Команды: /state, /poke, /soulkiller, /senses, /pause, /resume, /exit"
        )

        self._update_status()
        visor = self.query_one("#visor-panel", NeuroVisor)
        visor.refresh_view()

        self._anim_timer = self.set_interval(0.2, self._animate_tick)
        self.heartbeat.start()
        self.query_one("#user-input", Input).focus()

    def on_unmount(self):
        if self._anim_timer is not None:
            self._anim_timer.stop()
        self.heartbeat.stop()

    def _animate_tick(self) -> None:
        visor = self.query_one("#visor-panel", NeuroVisor)
        visor.refresh_view()

    def _update_status(self) -> None:
        state = self.agent.state
        label = state.mood_label() if hasattr(state, "mood_label") else "neutral"
        pause_str = "PAUSED" if self.paused else "ACTIVE"
        status = self.query_one("#status-line", Static)
        status.update(
            f" {self.profile.name} | Mood: {label} | "
            f"Energy: {getattr(state, 'energy', 0.5):.2f} | "
            f"Trust: {getattr(state, 'trust', 0.3):.2f} | "
            f"L{self.profile.access_level} | {pause_str}"
        )

    @work(thread=True)
    def _trigger_initiative(self, event) -> None:
        try:
            msg = self.agent.initiate(event)
            if msg:
                self.call_from_thread(self._on_response_ready, msg)
        except Exception as exc:
            self.call_from_thread(self._on_response_error, str(exc))

    @work(thread=True)
    def _process_user_message(self, text: str) -> None:
        try:
            response = self.agent.respond(text)
            self.call_from_thread(self._on_response_ready, response)
        except Exception as exc:
            self.call_from_thread(self._on_response_error, str(exc))

    def _on_response_ready(self, response: str) -> None:
        visor = self.query_one("#visor-panel", NeuroVisor)
        visor.mode = "IDLE"
        visor.upload_pct = 0
        visor.refresh_view()
        self._show_agent_message(response)
        self._update_status()

    def _on_response_error(self, error_text: str) -> None:
        visor = self.query_one("#visor-panel", NeuroVisor)
        visor.mode = "GLITCH"
        visor.upload_pct = 0
        visor.refresh_view()
        chat = self.query_one("#chat-panel", RichLog)
        chat.write(f"[bold #ff2a4a][ERROR] {error_text}[/]")

    def _show_agent_message(self, text: str) -> None:
        chat = self.query_one("#chat-panel", RichLog)
        chat.write(f"[bold #ff2a85]{self.profile.name} >[/] {text}")
        self._update_status()

    async def on_input_submitted(self, event):
        text = event.value.strip()
        if not text:
            return

        inp = self.query_one("#user-input", Input)
        inp.value = ""
        chat = self.query_one("#chat-panel", RichLog)
        cmd = text.lower()

        if cmd == "/exit":
            self.exit()
            return

        if cmd == "/state":
            s = self.agent.state
            chat.write(
                f"[#00f0ff][STATE] Mood: {getattr(s, 'mood', 0.0):+.2f} | "
                f"Energy: {getattr(s, 'energy', 0.5):.2f} | "
                f"Trust: {getattr(s, 'trust', 0.3):.2f} | "
                f"Curiosity: {getattr(s, 'curiosity', 0.5):.2f}[/]"
            )
            return

        if cmd == "/pause":
            self.paused = True
            self.heartbeat.paused.set()
            self._update_status()
            chat.write("[#ffe600][SYSTEM] Фоновая инициатива на паузе.[/]")
            return

        if cmd == "/resume":
            self.paused = False
            self.heartbeat.paused.clear()
            self._update_status()
            chat.write("[#00ff66][SYSTEM] Фоновая инициатива возобновлена.[/]")
            return

        if cmd == "/senses":
                try:
                    snap = read_snapshot()
                    visor = self.query_one("#visor-panel", NeuroVisor)
                    visor.mode = "GLITCH"
                    visor.refresh_view()
                    app_name = getattr(snap, "app", getattr(snap, "active_app", "unknown"))
                    win_title = getattr(snap, "title", getattr(snap, "window_title", str(snap)))
                    chat.write(f"[#00f0ff][SENSES] Активное окно: {app_name} — {win_title}[/]")
                    visor.mode = "IDLE"
                except Exception as exc:
                    chat.write(f"[#ff2a4a][SENSES ERROR] {exc}[/]")
                return

        if cmd == "/soulkiller":
                if hasattr(self.agent, "memory") and hasattr(self.agent.memory, "clear"):
                    self.agent.memory.clear()
                elif hasattr(self.agent, "memory") and hasattr(self.agent.memory, "messages"):
                    self.agent.memory.messages.clear()
                visor = self.query_one("#visor-panel", NeuroVisor)
                visor.mode = "GLITCH"
                visor.refresh_view()
                chat.write("[bold #ff2a4a][SOULKILLER EXECUTED][/] Старая память стёрта. Ядро перезагружено.")
                visor.mode = "IDLE"
                self._update_status()
                return

        if cmd == "/poke":
                chat.write("[dim #8892b0]> /poke (сигнал инициативы)[/]")
                visor = self.query_one("#visor-panel", NeuroVisor)
                visor.mode = "THINKING"
                visor.upload_pct = 10
                visor.refresh_view()
                event = Event(reason="user_poke", description="Пользователь позвал энграмму")
                self._trigger_initiative(event)
                return

        # Обычное сообщение пользователя
        chat.write(f"[bold #00ff66]> Вы:[/] {text}")
        visor = self.query_one("#visor-panel", NeuroVisor)
        visor.mode = "THINKING"
        visor.upload_pct = 5
        visor.refresh_view()
        self._process_user_message(text)

def run_tui(agent, profile=None) -> None:
    """Точка входа для запуска TUI-приложения."""
    app = ASkinTUI(agent=agent, profile=profile)
    app.run()
