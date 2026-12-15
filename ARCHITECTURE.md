# AIsoul Architecture v0.5

## Структура проекта

```
ASkin/
├── main.py               # Точка входа, выбор персонажа, запуск TUI
├── core/
│   ├── agent.py          # ASkinAgent - главный класс агента
│   ├── heartbeat.py      # Фоновый поток (пульс), инициатива
│   ├── notifier.py       # Каналы доставки (console/toast)
│   ├── profile.py        # Выбор и сохранение Luxi/Lux
│   └── tui.py            # Textual TUI с киберпанк-стилем
├── soul/
│   ├── state.py          # Эмоциональное состояние (4 параметра)
│   ├── appraisal.py      # Восприятие эмодзи/ключевых слов
│   ├── persona.py        # Загрузка персонажа Luxi/Lux
│   ├── user_model.py     # UserProfile с памятью и доверием
│   └── emoticons.py      # Парсинг )) (( :D капслока
├── llm/
│   ├── base.py           # Интерфейс LLMClient
│   ├── mock.py           # Заглушка без API
│   └── openai_client.py  # OpenAI-совместимый API
├── memory/
│   └── store.py          # История диалога (memory.json)
├── config/
│   ├── settings.py       # Настройки (.env)
│   ├── persona_luxi.py   # Характер Luxi
│   └── persona_lux.py    # Характер Lux
├── tests/                # 57 тестов
├── assets/
│   ├── luxi/             # Портреты Luxi (4 состояния)
│   └── lux/              # Портреты Lux (4 состояния)
└── .gitignore
```

## Основные компоненты

- **ASkinAgent**: Связывает все части (мозг, память, состояние, профиль)
- **UserProfile**: Хранит наблюдения о пользователе (память, доверие, стиль)
- **TUI**: Textual с киберпанк-стилем, неоновыми акцентами, анимацией
- **Heartbeat**: Фоновый поток, раз в 15 сек читает датчики
- **Notifiers**: ConsoleNotifier, WindowsToastNotifier (откат при ошибке)
- **Emoticons**: Парсинг )) (( :D и других знаков для оценки настроения
- **Profile**: Выбор Luxi/Lux при первом запуске, сохранение в profile.json

## Уровни доступа

- **L0**: Только чат (без действий)
- **L1**: Безопасные программы по /yes (Блокнот, Калькулятор)
- **L2**: Расширенный доступ к рабочей папке

## Нейро-визор и Протокол взлома

- **Нейро-визор** (`core/tui.py:Neurovisor`): анимированные глаза с 3-фазным морганием, 7 состояний эмоций, глитч-эффект и красное сканирование в THINKING-режиме
- **Протокол взлома**: при генерации ответа портрет-контейнер переключается на красную рамку, запускается MatrixEffect (hex-коды) и ProgressBar (бегущая строка)
- **Команды**: `/soulkiller` (сброс памяти и состояния), `/poke` (инициатива агента), `/senses` (снимок датчиков), `/pause`/`/resume` (пульс)
- **soul/persona.py**: делегирует сбор системного промпта в `persona_luxi.py`/`persona_lux.py`, дефолтное имя — из профиля, шаблонные вопросы убраны анти-клише промптом

## Технологии

- Python 3.14
- Textual 8.2 (TUI)
- textual.app.App.run_test() для headless-тестов
- JSON для персистентности (profile.json, user_profile.json, memory.json, state.json)
