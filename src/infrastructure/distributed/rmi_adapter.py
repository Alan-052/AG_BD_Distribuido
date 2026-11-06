"""Simulación de invocación remota de métodos (RMI) sobre mensajes MPI.

Cada mensaje es un diccionario {"method": ..., "args": ..., "from": rank}.
El nodo receptor busca el método registrado y lo ejecuta (estilo RMI).
"""
from typing import Any, Callable, Dict

from src.infrastructure.distributed.mpi_adapter import MPIAdapter


class RMIAdapter:
    TAG_RMI = 77

    def __init__(self, mpi: MPIAdapter):
        self.mpi = mpi
        self._methods: Dict[str, Callable] = {}

    def register(self, name: str, func: Callable) -> None:
        """Expone un método para que otros nodos lo invoquen."""
        self._methods[name] = func

    def invoke_remote(self, dest: int, method: str, *args: Any) -> None:
        msg = {"method": method, "args": args, "from": self.mpi.rank}
        self.mpi.send(msg, dest=dest, tag=self.TAG_RMI)

    def serve_one(self) -> Any:
        """Espera un mensaje RMI y ejecuta el método solicitado."""
        msg = self.mpi.recv(tag=self.TAG_RMI)
        func = self._methods.get(msg["method"])
        if func is None:
            raise AttributeError(f"Método remoto no registrado: {msg['method']}")
        return func(*msg["args"])
