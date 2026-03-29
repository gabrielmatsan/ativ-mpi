import random 
 # pylint: disable=no-name-in-module
from mpi4py import MPI 


command = MPI.COMM_WORLD # comunicador entre processos
rank = command.Get_rank() #  id de processos
size = command.Get_size() # numero de processos



regioes = [
  "Brasil",
  "Argentina",
  "Espanha",
]

regiao = regioes[rank] if rank < len(regioes) else "Região desconhecida"

temp_ref = 35.0 if rank == 0 else None

temp_ref = command.bcast(temp_ref, root=0)
# todos com temperatura 35.0

random.seed(rank * 42 + 17)
temp_local = temp_local = round(random.uniform(20.0, 45.0), 1)


if temp_local > temp_ref:
  status = 'Acima do limite'
  diferenca = temp_local - temp_ref
  detalhe = f"(+{diferenca:.1f}°C acima)"
else:
  status = 'Dentro do limite'
  diferenca = temp_ref - temp_local
  detalhe = f'Temperatura: {temp_local:.1f}°C, Limite: {temp_ref:.1f}°C, Diferença: {diferenca:.1f}°C'


print(
    f"[Sensor {rank}] {regiao:25s} | "
    f"Temp local: {temp_local:5.1f}°C | "
    f"Ref: {temp_ref}°C | "
    f"{status} {detalhe}"
)

command.Barrier()  # Espera todos os processos chegarem aqui
 
if rank == 0:
    print("-" * 60)
    print("[Central] Monitoramento concluído.")