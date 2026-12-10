import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import exception_hook
from exception_hook import ExceptionHook
import main as startup_main
import breakingdown.app as packaged_app


class FakeApp:
    def activeWindow(self):
        return "active-window"


def test_exception_hook_installs_and_shows_generic_message(monkeypatch):
    calls = []
    monkeypatch.setattr(
        exception_hook.QMessageBox,
        "critical",
        lambda *args: calls.append(args),
    )
    hook = ExceptionHook(FakeApp())

    hook.install()
    try:
        raise RuntimeError("internal detail")
    except RuntimeError as error:
        hook.handle_exception(type(error), error, error.__traceback__)

    assert sys.excepthook == hook.handle_exception
    assert calls == [
        (
            "active-window",
            "Error inesperado",
            "Ocurrió un error inesperado. La aplicación continuará funcionando.",
        )
    ]


class FakeApplication(FakeApp):
    def __init__(self, args):
        self.args = args
        self.installed_hook = None

    def exec(self):
        return 7


class FakeHook:
    instances = []

    def __init__(self, app):
        self.app = app
        self.installed = False
        self.instances.append(self)

    def install(self):
        self.installed = True


def test_both_startup_paths_install_exception_hook(monkeypatch):
    FakeHook.instances.clear()
    monkeypatch.setattr(startup_main, "QApplication", FakeApplication)
    monkeypatch.setattr(startup_main, "ExceptionHook", FakeHook)
    monkeypatch.setattr(startup_main, "Controlador_de_aplicacion", lambda: object())
    monkeypatch.setattr(startup_main.sys, "argv", [])
    monkeypatch.setattr(startup_main.sys, "exit", lambda result: None)

    startup_main.main()

    monkeypatch.setattr(packaged_app, "QApplication", FakeApplication)
    monkeypatch.setattr(packaged_app, "ExceptionHook", FakeHook)
    monkeypatch.setattr(packaged_app, "Controlador_de_aplicacion", lambda: object())
    assert packaged_app.main() == 7

    assert len(FakeHook.instances) == 2
    assert all(hook.installed for hook in FakeHook.instances)
    assert all(isinstance(hook.app, FakeApplication) for hook in FakeHook.instances)
