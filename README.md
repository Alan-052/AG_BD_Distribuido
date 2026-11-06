<<<<<<< HEAD
# AG distribuido para el TSP (30 ciudades)

## Instalación
    pip install -r requirements.txt

## Configuración
Edita `src/config/db_config.py` con la IP del nodo maestro y las credenciales de MySQL.

## Ejecución (desde la carpeta `proyecto/`)
    python -m src.main

## Estructura
- `resources/`  matriz de distancias (txt)
- `src/domain/`  modelos y lógica del AG (sin dependencias de red ni GUI)
- `src/infrastructure/`  MySQL, MPI y RMI
- `src/presentation/`  GUI (tkinter) y controlador
- `src/config/`  configuración de la BD
=======
# proyecto_distribuidos
>>>>>>> 4e3cbfadca21a3c5c74171c01dbf1dd04305cfe7
