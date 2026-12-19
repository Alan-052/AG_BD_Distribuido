# AG Distribuido para TSP (MPI + MySQL + Tkinter)

Implementación de un **Algoritmo Genético distribuido para el Problema del Agente Viajero (TSP, 30 ciudades)** con interfaz gráfica en Tkinter, evaluación paralela mediante **MPI (`mpi4py`)** y persistencia/lectura en un clúster **MySQL** con esquema Master–Réplicas.

> **Contexto académico y autoría:** Proyecto desarrollado en equipo para prácticas de sistemas distribuidos y computación paralela. Esta versión pública sanitiza direcciones IP y credenciales del entorno de laboratorio.

## Arquitectura y flujo

- **Interfaz (`MainWindow`):** captura hiperparámetros (población, recombinación, mutación, generaciones), el estado de selección de nodos/núcleos desde `CLUSTER_NODES` y muestra la tabla de estadísticas en tiempo real.
- **Motor MPI (`src/mpi_runner.py`):** 
  1. **Broadcast:** Rank 0 difunde parámetros y matriz de distancias a todos los rangos.
  2. **Scatter / Gather:** a partir de la generación 2 (cuando `size > 1`), el maestro genera descendencia, la divide en bloques y cada rango evalúa su subpoblación localmente antes de reunir resultados.
  3. **Eventos JSON por `stdout`:** emite líneas `step` por generación y `done` al finalizar (con historial, mejor ruta, tiempo transcurrido y registro histórico).
- **Persistencia (`MySQLRepository`):** escrituras (`INSERT`) dirigidas al nodo maestro y consultas históricas (`SELECT`) configurables vía `DBConfig`.

## Estructura principal

```text
├── resources/
│   └── matriz_distancias.txt
├── src/
│   ├── config/
│   │   ├── cluster_config.py
│   │   └── db_config.py
│   ├── domain/
│   │   ├── models/
│   │   └── services/
│   ├── infrastructure/
│   │   ├── distributed/
│   │   └── persistence/
│   ├── main.py
│   └── mpi_runner.py
└── requirements.txt
```
## Instalación
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

## Ejecución
Interfaz gráfica

python -m src.main
Runner MPI directo (ejemplo)
mpiexec -n <N_PROCS> --hostfile hosts .venv/bin/python -m src.mpi_runner
## Despliegue y sincronización en clúster (referencia)

ssh <USER>@<MASTER_IP> "mkdir -p <PROJECT_PARENT_DIR>"
scp -r <PROJECT_DIR> <USER>@<NODE_IP>:<PROJECT_PARENT_DIR>/
rsync -avz <PROJECT_DIR>/ <USER>@<NODE_IP>:<PROJECT_DIR>/
## Notas y limitaciones conocidas
Si MySQL no está disponible, el runner captura la excepción, imprime [WARN BD] en stderr y continúa emitiendo el resultado final.

La selección o habilitación efectiva de nodos en tiempo de ejecución depende de cómo esté levantado el entorno MPI y la conectividad de red entre nodos.

## Créditos
@Hector-Ruben: configuración de MySQL en los nodos réplica/esclavo.

@BertNE999: diseño inicial del algoritmo genético y primera versión del programa.

## Vista previa

![Interfaz y gráfica de convergencia del AG distribuido](docs/gui-results.png)
