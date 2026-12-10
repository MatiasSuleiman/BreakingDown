import sys

from PyQt6.QtWidgets import QApplication

from main import Controlador_de_aplicacion
from breakingdown_status import RunningMarker


def main() -> int:
    app = QApplication(sys.argv)
    marker = RunningMarker()
    recovery_pending = marker.start()
    app.aboutToQuit.connect(marker.stop)
    app.controlador_de_aplicacion = Controlador_de_aplicacion(recovery_pending)
    return app.exec()
