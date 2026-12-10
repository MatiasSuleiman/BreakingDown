import sys

from PyQt6.QtWidgets import QApplication

from exception_hook import ExceptionHook, guarded_qt_callback
from main import Controlador_de_aplicacion
from breakingdown_status import RunningMarker


def main() -> int:
    app = QApplication(sys.argv)
    app.exception_hook = ExceptionHook(app)
    app.exception_hook.install()
    marker = RunningMarker()
    recovery_pending = marker.start()
    app.aboutToQuit.connect(guarded_qt_callback(marker.stop))
    app.controlador_de_aplicacion = Controlador_de_aplicacion(recovery_pending)
    return app.exec()
