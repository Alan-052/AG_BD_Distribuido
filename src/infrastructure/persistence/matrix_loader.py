"""Carga la matriz de distancias (30x30) desde la carpeta resources."""
import os
from typing import Optional

import numpy as np


class MatrixLoader:
    N_CITIES = 30

    @staticmethod
    def default_path() -> str:
        base = os.path.dirname(os.path.abspath(__file__))
        # persistence -> infrastructure -> src -> proyecto
        root = os.path.abspath(os.path.join(base, "..", "..", ".."))
        return os.path.join(root, "resources", "matriz_distancias.txt")

    @classmethod
    def load(cls, path: Optional[str] = None) -> np.ndarray:
        path = path or cls.default_path()
        matrix = np.loadtxt(path, dtype=float)
        if matrix.shape != (cls.N_CITIES, cls.N_CITIES):
            raise ValueError(
                f"La matriz debe ser {cls.N_CITIES}x{cls.N_CITIES}, se leyó {matrix.shape}")
        return matrix
