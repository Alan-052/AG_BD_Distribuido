"""Punto de entrada principal de la aplicación."""
from src.presentation.controllers.main_controller import MainController
from src.presentation.views.main_window import MainWindow


def main():
    window = MainWindow()
    MainController(window)
    window.mainloop()


if __name__ == "__main__":
    main()