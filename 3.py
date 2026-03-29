from mpi4py import MPI
import random
comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

# primeiro rank, valor randomico
if rank == 0:
    valor = random.randint(1, 100)
    print(f"[Processo {rank}] Valor inicial: {valor}")
    comm.send(valor, dest=1)
else:
  # recebe o valor do processo anterior
    valor = comm.recv(source=rank - 1)
    valor *= rank
    print(f"[Processo {rank}] Recebeu e multiplicou por {rank} -> {valor}")

# se nao for o ultimo processo, envia o valor para o proximo processo
    if rank < size - 1:
        comm.send(valor, dest=rank + 1)
    else:
        print("-" * 40)
        print(f"[Processo {rank}] Valor final do pipeline: {valor}")
