"""Persistence for the current breakdown and application run marker."""
import json
import os
from datetime import datetime
from pathlib import Path
import sys
from types import SimpleNamespace


def default_data_directory():
    if sys.platform == "win32":
        base = os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming"))
    elif sys.platform == "darwin":
        base = str(Path.home() / "Library" / "Application Support")
    else:
        base = os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local" / "share"))
    return Path(base) / "BreakingDown"


def mail_to_record(mail, description="", minutes=0):
    date = getattr(mail, "date", None)
    return {
        "uid": str(getattr(mail, "uid", "")),
        "subject": getattr(mail, "subject", ""),
        "body": getattr(mail, "text", getattr(mail, "body", "")),
        "sender": getattr(mail, "from_", getattr(mail, "sender", "")),
        "recipients": list(getattr(mail, "to", getattr(mail, "recipients", [])) or []),
        "date": date.isoformat() if hasattr(date, "isoformat") else str(date or ""),
        "description": description,
        "minutes": int(minutes or 0),
    }


def record_to_mail(record):
    try:
        date = datetime.fromisoformat(record.get("date", ""))
    except (TypeError, ValueError):
        date = datetime.min
    return _RestoredMail(
        uid=record.get("uid", ""), subject=record.get("subject", ""),
        text=record.get("body", ""), from_=record.get("sender", ""),
        to=record.get("recipients", []), date=date,
    )


class _RestoredMail(SimpleNamespace):
    """A restored mail must be usable as a key in System_Facade dictionaries."""

    __eq__ = object.__eq__
    __hash__ = object.__hash__


class BreakdownStatusSaver:
    BLOCK = "mostrador_de_agregados"

    def __init__(self, directory=None):
        self.directory = Path(directory) if directory else default_data_directory()
        self.path = self.directory / "breakingdown_app_status.JSON"

    def save_records(self, records):
        self.directory.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        try:
            existing = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}
            if not isinstance(existing, dict):
                existing = {}
        except (OSError, json.JSONDecodeError):
            existing = {}
        existing[self.BLOCK] = records
        temporary.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(temporary, self.path)

    def load_records(self, path=None):
        source = Path(path) if path else self.path
        try:
            data = json.loads(source.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []
        records = data.get(self.BLOCK, []) if isinstance(data, dict) else []
        return records if isinstance(records, list) else []


class RunningMarker:
    def __init__(self, directory=None):
        self.path = (Path(directory) if directory else default_data_directory()) / "breakingdown_running.json"

    def start(self):
        try:
            previous = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            previous = 0
        self.recovery_pending = previous == 1
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("1", encoding="utf-8")
        return self.recovery_pending

    def stop(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("0", encoding="utf-8")
