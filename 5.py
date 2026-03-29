import random
from mpi4py import MPI

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

# === 1. MPI_Bcast: rank 0 distribui parâmetros globais da simulação ===
if rank == 0:
    parametros = {
        "iteracoes": 5,
        "fator_difusao": 0.25,
    }
    print(f"[Processo 0] Distribuindo parâmetros: {parametros}")
else:
    parametros = None

parametros = comm.bcast(parametros, root=0)

iteracoes = parametros["iteracoes"]
fator = parametros["fator_difusao"]

# cada processo tem uma parte da grade (1D para simplificar)
tamanho_local = 6
random.seed(rank * 42 + 13)
grade = [round(random.uniform(10.0, 40.0), 1) for _ in range(tamanho_local)]

print(f"[Processo {rank}] Grade inicial: {grade}")

# === 2. Simulação iterativa com troca de bordas (Send/Recv) ===
for it in range(iteracoes):
    # troca de bordas com vizinhos usando MPI_Send e MPI_Recv
    borda_esq_recebida = None
    borda_dir_recebida = None

    vizinho_esq = rank - 1 if rank > 0 else MPI.PROC_NULL
    vizinho_dir = rank + 1 if rank < size - 1 else MPI.PROC_NULL

    # envia borda esquerda para vizinho da esquerda, recebe borda direita do vizinho da direita
    if vizinho_esq != MPI.PROC_NULL:
        comm.send(grade[0], dest=vizinho_esq, tag=10)
    if vizinho_dir != MPI.PROC_NULL:
        borda_dir_recebida = comm.recv(source=vizinho_dir, tag=10)

    # envia borda direita para vizinho da direita, recebe borda esquerda do vizinho da esquerda
    if vizinho_dir != MPI.PROC_NULL:
        comm.send(grade[-1], dest=vizinho_dir, tag=20)
    if vizinho_esq != MPI.PROC_NULL:
        borda_esq_recebida = comm.recv(source=vizinho_esq, tag=20)

    # atualiza a grade local usando difusão simples
    nova_grade = grade[:]
    for i in range(tamanho_local):
        esq = grade[i - 1] if i > 0 else borda_esq_recebida
        dir = grade[i + 1] if i < tamanho_local - 1 else borda_dir_recebida

        if esq is not None and dir is not None:
            nova_grade[i] = round(grade[i] + fator * (esq - 2 * grade[i] + dir), 2)

    grade = nova_grade

    comm.Barrier()

print(f"[Processo {rank}] Grade final: {grade}")

# === 3. MPI_Reduce: agregar resultados finais ===
media_local = sum(grade) / len(grade)
temp_max_local = max(grade)
temp_min_local = min(grade)

media_soma = comm.reduce(media_local, op=MPI.SUM, root=0)
temp_max_global = comm.reduce(temp_max_local, op=MPI.MAX, root=0)
temp_min_global = comm.reduce(temp_min_local, op=MPI.MIN, root=0)

if rank == 0:
    print("=" * 60)
    print(f"[Central] Resultado da simulação após {iteracoes} iterações:")
    print(f"  Temperatura média global: {round(media_soma / size, 2)}°C")
    print(f"  Temperatura máxima global: {temp_max_global}°C")
    print(f"  Temperatura mínima global: {temp_min_global}°C")
