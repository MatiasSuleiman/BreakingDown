import logging
import os
import sys
import traceback
from functools import wraps
from pathlib import Path
from logging.handlers import RotatingFileHandler

from PyQt6.QtWidgets import QMessageBox


class ExceptionHook:
    """Show a user-friendly message for uncaught Python exceptions."""

    def __init__(self, app):
        self.app = app
        self.logger = logging.getLogger("breakingdown.errors")
        self.logger.setLevel(logging.ERROR)
        if not self.logger.handlers:
            if sys.platform == "darwin":
                base = Path.home() / "Library" / "Application Support"
            elif sys.platform == "win32":
                base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
            else:
                base = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local" / "state"))
            log_path = base / "BreakingDown" / "breakingdown_errors.log"
            try:
                log_path.parent.mkdir(parents=True, exist_ok=True)
                handler = RotatingFileHandler(log_path, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
                handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
                self.logger.addHandler(handler)
            except OSError:
                self.logger.addHandler(logging.StreamHandler(sys.stderr))

    def install(self):
        sys.excepthook = self.handle_exception

    def handle_exception(self, exception_type, exception, traceback_object):
        self.logger.error(
            "Uncaught application exception",
            exc_info=(exception_type, exception, traceback_object),
        )

        QMessageBox.critical(
            self.app.activeWindow(),
            "Error inesperado",
            "Ocurrió un error inesperado. La aplicación continuará funcionando.",
        )


def guarded_qt_callback(callback):
    """Prevent Python exceptions from escaping into Qt's C++ event loop."""
    import inspect

    try:
        signature = inspect.signature(callback)
        accepts_varargs = any(
            parameter.kind is inspect.Parameter.VAR_POSITIONAL
            for parameter in signature.parameters.values()
        )
        positional_limit = sum(
            parameter.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
            for parameter in signature.parameters.values()
        )
    except (TypeError, ValueError):
        accepts_varargs = True
        positional_limit = 0

    @wraps(callback)
    def guarded(*args, **kwargs):
        try:
            if not accepts_varargs:
                args = args[:positional_limit]
            return callback(*args, **kwargs)
        except Exception:
            app = None
            try:
                from PyQt6.QtWidgets import QApplication

                app = QApplication.instance()
                hook = getattr(app, "exception_hook", None) if app is not None else None
                if hook is not None:
                    hook.handle_exception(*sys.exc_info())
                else:
                    traceback.print_exc()
            except Exception:
                traceback.print_exc()
        return None

    return guarded
