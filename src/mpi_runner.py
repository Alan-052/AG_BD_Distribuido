"""Motor de ejecución distribuida MPI invocado desde la GUI."""
import json
import sys
import time

from src.domain.models.statistics import GenerationStatistics
from src.domain.services.genetic_algorithm import GeneticAlgorithm
from src.domain.services.statistics_calculator import StatisticsCalculator
from src.infrastructure.distributed.mpi_adapter import MPIAdapter
from src.infrastructure.persistence.matrix_loader import MatrixLoader
from src.infrastructure.persistence.mysql_repository import MySQLRepository


def emit(event: dict) -> None:
    """Envía eventos JSON en una sola línea hacia el controlador de la GUI."""
    print(json.dumps(event), flush=True)


def main():
    mpi = MPIAdapter()

    if mpi.is_master:
        # Rank 0 recibe parámetros por argumento CLI (JSON)
        params = json.loads(sys.argv[1])
        matrix = MatrixLoader.load()
    else:
        params = None
        matrix = None

    # 1. Difusión (Broadcast) de parámetros y matriz a todo el clúster
    params = mpi.broadcast(params, root=0)
    matrix = mpi.broadcast(matrix, root=0)

    generaciones = params["generaciones"]
    total_nodes = mpi.size

    if mpi.is_master:
        ga = GeneticAlgorithm(
            matrix,
            params["poblacion"],
            params["p_cruce"],
            params["p_mutacion"]
        )
        inicio = time.time()
        poblacion = ga.initial_population()
        historial = []
        stats_buffer = []
        mejor_global = ga.best_of(poblacion).copy()

    for g in range(1, generaciones + 1):
        if g > 1:
            if total_nodes > 1:
                if mpi.is_master:
                    # Genera los hijos sin evaluar y los parte en chunks
                    offspring = ga.generate_offspring(poblacion)
                    chunk_size = len(offspring) // total_nodes
                    chunks = [
                        offspring[i * chunk_size:(i + 1) * chunk_size]
                        for i in range(total_nodes - 1)
                    ]
                    chunks.append(offspring[(total_nodes - 1) * chunk_size:])
                else:
                    chunks = None

                # 2. Dispersión (Scatter) de sub-poblaciones hacia todos los nodos
                sub_pop = mpi.scatter(chunks, root=0)

                # Cada proceso (Rank 0..N-1) evalúa su fragmento localmente
                if sub_pop:
                    for ind in sub_pop:
                        ind.evaluate(matrix)

                # 3. Concentración (Gather) de fragmentos evaluados hacia Rank 0
                evaluated_chunks = mpi.gather(sub_pop, root=0)

                if mpi.is_master:
                    poblacion = [ind for chunk in evaluated_chunks for ind in chunk]
            else:
                if mpi.is_master:
                    poblacion = ga.next_generation(poblacion)

        if mpi.is_master:
            stats: GenerationStatistics = StatisticsCalculator.calculate(g, poblacion)
            historial.append(stats.mejor_aptitud)
            stats_buffer.append(stats)

            mejor_actual = ga.best_of(poblacion)
            if mejor_actual.distance < mejor_global.distance:
                mejor_global = mejor_actual.copy()

            emit({
                "type": "step",
                "generacion": stats.generacion,
                "mejor": stats.mejor_aptitud,
                "peor": stats.peor_aptitud,
                "promedio": stats.promedio,
                "desv": stats.desv_estandar,
            })

    if mpi.is_master:
        elapsed = time.time() - inicio
        registro = None
        repo = MySQLRepository()
        try:
            repo.connect()
            repo.save_many(stats_buffer)
            registro = repo.get_best_historical()
            repo.close()
        except Exception as e:
            print(f"[WARN BD] No se pudo guardar/leer en MySQL: {e}", file=sys.stderr, flush=True)

        emit({
            "type": "done",
            "historial": historial,
            "ruta": mejor_global.as_route(),
            "elapsed": elapsed,
            "registro": list(registro) if registro else None,
        })


if __name__ == "__main__":
    main()