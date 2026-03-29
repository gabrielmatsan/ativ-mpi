import random
from mpi4py import MPI

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

# cada processo gera um conjunto de valores financeiros
random.seed(rank * 31 + 5)
dados = [round(random.uniform(100.0, 10000.0), 2) for _ in range(5)]

max_local = max(dados)
print(f"[Processo {rank}] Dados: {dados} | Máximo local: {max_local}")

# MPI_Reduce com operação de máximo
max_global = comm.reduce(max_local, op=MPI.MAX, root=0)

# identificar qual processo tem o valor máximo usando MAXLOC
max_com_rank = comm.reduce((max_local, rank), op=MPI.MAXLOC, root=0)

comm.Barrier()

if rank == 0:
    print("-" * 60)
    print(f"[Central] Maior valor global: {max_global}")
    print(f"[Central] Identificado no processo de rank {max_com_rank[1]}")
