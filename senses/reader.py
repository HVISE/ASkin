from datetime import datetime

from senses.apps import classify
from senses.snapshot import Snapshot
from senses.windows_api import get_foreground, get_idle_seconds


def read_snapshot() -> Snapshot:
    """Считывает датчики и собирает один Snapshot. Ничего не сохраняется на диск."""
    process, title = get_foreground()
    activity, detail = classify(process, title)
    return Snapshot(
        activity=activity,
        detail=detail,
        idle_seconds=get_idle_seconds(),
        hour=datetime.now().hour,
    )