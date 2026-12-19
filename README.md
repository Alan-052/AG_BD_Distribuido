# AG Distribuido para TSP (MPI + MySQL + Tkinter)

Implementación de un **Algoritmo Genético distribuido para el Problema del Agente Viajero (TSP, 30 ciudades)** con interfaz gráfica en Tkinter, evaluación paralela mediante **MPI (`mpi4py`)** y persistencia/lectura en un clúster **MySQL** con esquema Master–Réplicas.

> **Contexto académico y autoría:** Proyecto desarrollado en equipo para prácticas de sistemas distribuidos / computación paralela. Esta versión pública sanitiza direcciones IP y credenciales del entorno de laboratorio.

## Arquitectura y flujo

- **Interfaz (`MainWindow`):** captura hiperparámetros (población, recombinación, mutación, generaciones), estado de selección de nodos/núcleos desde `CLUSTER_NODES` y muestra la tabla de estadísticas en tiempo real.
- **Motor MPI (`src/mpi_runner.py`):**
  1. **Broadcast:** Rank 0 difunde parámetros y matriz de distancias a todos los rangos.
  2. **Scatter / Gather:** a partir de la generación 2 (cuando `size > 1`), el maestro genera descendencia, la divide en bloques y cada rango evalúa su subpoblación localmente antes de reunir resultados.
  3. **Eventos JSON por `stdout`:** emite líneas `step` por generación y `done` al finalizar (con historial, mejor ruta, tiempo transcurrido y registro histórico).
- **Persistencia (`MySQLRepository`):** escrituras (`INSERT`) dirigidas al nodo maestro y consultas históricas (`SELECT`) configurables vía `DBConfig`.

## Estructura principal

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
