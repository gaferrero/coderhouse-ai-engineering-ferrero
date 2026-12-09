import asyncio
import random
import time

# Definir 3 llamadas a diferentes modelos
# gpt_4_call
# claude_3_call
# local_llama_call

SEMAPHORE_TOTAL_CALLS=2
TIMEOUT_SEC=2
TOTAL_TASK=10


# timeout de 2 segundos

async def model_call(sem):
	print(f"[{time.time():.3f}] Iniciando llamada a modelo")
	async with sem:
		latency = random.uniform(0.5, 2.5)
		await asyncio.sleep(latency)
		return True


async def gpt_4_call(sem):
	return await model_call(sem)

async def claude_3_call(sem):
	return await model_call(sem)

async def local_llama_call(sem):
	return await model_call(sem)


# Ejecución de 2 simulaciones simultareas

async def orchestrator(sem):
	try:
		async with asyncio.timeout(TIMEOUT_SEC):
			results = await asyncio.gather(
		        	gpt_4_call(sem),
		        	claude_3_call(sem),
		        	local_llama_call(sem),
		        	return_exceptions=True # Crucial para que un fallo no tumbe todo
		    	)
	except TimeoutError:
		print(f"[{time.time():.3f}] El orquestador superó los {TIMEOUT_SEC}s. Aplicando estrategia de fallback...")
		return False

	return all(r is True for r in results)

async def main():
	sem = asyncio.Semaphore(SEMAPHORE_TOTAL_CALLS)
	tasks = [orchestrator(sem) for i in range(TOTAL_TASK)]
	print(f"[{time.time():.3f}] Inicializando {TOTAL_TASK} orquestadores")
	results = await asyncio.gather(*tasks, return_exceptions=True)
	success = 0
	for i in range(len(results)):
		if results[i]:
			success = success + 1

	print(f'Total de Processo Terminados con éxito {str(success)}/{TOTAL_TASK}')

if __name__ == "__main__":
	asyncio.run(main())
