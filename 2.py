import random
from mpi4py import MPI

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

random.seed(rank * 42 + 7)
erros_local = random.randint(0, 50)

print(f"[Nó {rank}] Erros registrados: {erros_local}")

total_erros = comm.reduce(erros_local, op=MPI.SUM, root=0)

comm.Barrier()

if rank == 0:
    print("-" * 40)
    print(f"[Central] Total de erros no sistema: {total_erros}")
