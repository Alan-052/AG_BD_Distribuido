"""Wrapper de mpi4py para la comunicación del cluster."""
from mpi4py import MPI


class MPIAdapter:
    def __init__(self):
        self.comm = MPI.COMM_WORLD
        self.size: int = self.comm.Get_size()
        self.rank: int = self.comm.Get_rank()
        self.hostname: str = MPI.Get_processor_name()

    @property
    def is_master(self) -> bool:
        return self.rank == 0

    def info(self) -> str:
        return f"Proceso {self.rank}/{self.size} en el host {self.hostname}"

    def broadcast(self, data, root: int = 0):
        return self.comm.bcast(data, root=root)

    def scatter(self, data, root: int = 0):
        return self.comm.scatter(data, root=root)

    def gather(self, data, root: int = 0):
        return self.comm.gather(data, root=root)

    def send(self, data, dest: int, tag: int = 0) -> None:
        self.comm.send(data, dest=dest, tag=tag)

    def recv(self, source: int = MPI.ANY_SOURCE, tag: int = MPI.ANY_TAG):
        return self.comm.recv(source=source, tag=tag)

    def barrier(self) -> None:
        self.comm.Barrier()
