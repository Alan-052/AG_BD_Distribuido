"""Punto de entrada principal con soporte MPI usando operaciones colectivas."""
from src.infrastructure.distributed.mpi_adapter import MPIAdapter
from src.presentation.controllers.main_controller import MainController
from src.presentation.views.main_window import MainWindow


def main():
    mpi = MPIAdapter()

    if mpi.is_master:
        # Nodo Maestro (Rank 0): levanta la interfaz gráfica y coordina
        window = MainWindow()
        MainController(window, mpi)
        window.mainloop()
    else:
        # Nodos Esclavos (Rank > 0): entran al bucle sincronizado de trabajo
        worker_loop(mpi)


def worker_loop(mpi: MPIAdapter):
    """Bucle sincronizado para los nodos secundarios usando bcast, scatter y gather."""
    while True:
        # 1. Esperar parámetros de ejecución enviados por el maestro mediante difusión (broadcast)
        params = mpi.broadcast(None, root=0)
        if params == "EXIT" or params is None:
            break

        matrix = mpi.broadcast(None, root=0)
        generaciones = params["generaciones"]

        # 2. Ciclo de generaciones sincronizado con el maestro
        for g in range(1, generaciones + 1):
            if g > 1:
                # Recibir la porción de población asignada mediante dispersión (scatter)
                sub_population = mpi.scatter(None, root=0)

                if sub_population is not None:
                    # Cada esclavo evalúa su sub-población localmente
                    for ind in sub_population:
                        ind.evaluate(matrix)

                # Enviar de regreso la porción evaluada al maestro mediante concentración (gather)
                mpi.gather(sub_population, root=0)


if __name__ == "__main__":
    main()