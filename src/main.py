import sys
from PyQt6.QtWidgets import QApplication

try:
    from src.exception_hook import ExceptionHook, guarded_qt_callback
    from src.gui import Gui
    from src.ventana_de_login import Ventana_de_login
    from src.breakingdown_status import RunningMarker
except ModuleNotFoundError:
    from exception_hook import ExceptionHook, guarded_qt_callback
    from gui import Gui
    from ventana_de_login import Ventana_de_login
    from breakingdown_status import RunningMarker


class Controlador_de_aplicacion:
    def __init__(self, recovery_pending=False):
        self.recovery_pending = recovery_pending
        self.mostrar_login()

    def mostrar_login(self):
        self.interfaz_principal = Ventana_de_login()
        self.interfaz_principal.senal_de_login_exitoso.connect(
            guarded_qt_callback(self.al_iniciar_sesion_exitoso)
        )
        self.interfaz_principal.ventana.show()

    def al_iniciar_sesion_exitoso(self, sistema):
        interfaz_anterior = self.interfaz_principal
        opciones = {"al_volver_al_login": self.volver_al_login}
        if self.recovery_pending:
            opciones["recovery_pending"] = True
        self.interfaz_principal = Gui(sistema, **opciones)
        self.recovery_pending = False
        interfaz_anterior.ventana.close()

    def volver_al_login(self):
        interfaz_anterior = self.interfaz_principal
        self.mostrar_login()
        interfaz_anterior.ventana.close()


def main():
    aplicacion = QApplication(sys.argv)
    aplicacion.exception_hook = ExceptionHook(aplicacion)
    aplicacion.exception_hook.install()
    marker = RunningMarker()
    recovery_pending = marker.start()
    aplicacion.aboutToQuit.connect(guarded_qt_callback(marker.stop))
    controlador_de_aplicacion = Controlador_de_aplicacion(recovery_pending)
    sys.exit(aplicacion.exec())


if __name__ == "__main__":
    main()
