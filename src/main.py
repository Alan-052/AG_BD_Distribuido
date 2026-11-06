"""Punto de entrada principal.

Ejecución normal (GUI):
    python -m src.main          (desde la carpeta proyecto/)
"""
from src.presentation.controllers.main_controller import MainController
from src.presentation.views.main_window import MainWindow


def main():
    # TODO (siguiente fase): si se lanza con mpiexec y rank > 0, entrar en modo
    # "worker" (sin GUI) en lugar de abrir la ventana.
    window = MainWindow()
    MainController(window)
    window.mainloop()


if __name__ == "__main__":
    main()
