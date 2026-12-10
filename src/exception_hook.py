import logging
import sys

from PyQt6.QtWidgets import QMessageBox


class ExceptionHook:
    """Show a user-friendly message for uncaught Python exceptions."""

    def __init__(self, app):
        self.app = app

    def install(self):
        sys.excepthook = self.handle_exception

    def handle_exception(self, exception_type, exception, traceback_object):
        logging.getLogger(__name__).error(
            "Uncaught application exception",
            exc_info=(exception_type, exception, traceback_object),
        )

        QMessageBox.critical(
            self.app.activeWindow(),
            "Error inesperado",
            "Ocurrió un error inesperado. La aplicación continuará funcionando.",
        )
