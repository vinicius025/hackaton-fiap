import asyncio
import json
import logging
import os
import aio_pika
import httpx
from analyzer import analyze_diagram

logging.basicConfig(
    level=logging.INFO,
    format='{"time": "%(asctime)s", "level": "%(levelname)s", "service": "processing-service", "msg": "%(message)s"}',
)
logger = logging.getLogger(__name__)

RABBITMQ_URL    = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/")
UPLOAD_URL      = os.getenv("UPLOAD_SERVICE_URL", "http://upload-service:8001")
REPORTS_URL     = os.getenv("REPORTS_SERVICE_URL", "http://reports-service:8003")


async def update_status(analysis_id: str, status: str, error_msg: str = None):
    """Avisa o upload-service sobre o novo status da análise."""
    async with httpx.AsyncClient() as client:
        await client.put(
            f"{UPLOAD_URL}/uploads/{analysis_id}/status",
            json={"status": status, "error_msg": error_msg},
        )


async def save_report(analysis_id: str, result: dict):
    """Envia o relatório pronto para o reports-service salvar."""
    async with httpx.AsyncClient() as client:
        await client.post(
            f"{REPORTS_URL}/reports",
            json={"analysis_id": analysis_id, **result},
        )


async def process_message(message: aio_pika.IncomingMessage):
    """Processa uma mensagem da fila: analisa o diagrama com IA."""
    async with message.process():
        data = json.loads(message.body)
        analysis_id  = data["analysis_id"]
        file_path    = data["file_path"]
        content_type = data["content_type"]

        logger.info(f"Processando: {analysis_id}")

        try:
            # Atualiza status para EM PROCESSAMENTO
            await update_status(analysis_id, "PROCESSING")

            # Chama a IA para analisar o diagrama
            result = analyze_diagram(file_path, content_type)

            # Salva o relatório e atualiza o status para ANALISADO
            await save_report(analysis_id, result)
            await update_status(analysis_id, "ANALYZED")

            logger.info(f"Análise concluída com sucesso: {analysis_id}")

        except Exception as e:
            logger.error(f"Erro ao processar {analysis_id}: {e}")
            await update_status(analysis_id, "ERROR", str(e))


async def main():
    logger.info("Processing Service iniciado. Aguardando mensagens...")
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    channel    = await connection.channel()
    await channel.set_qos(prefetch_count=1)
    queue = await channel.declare_queue("diagrams.pending", durable=True)

    async with queue.iterator() as it:
        async for message in it:
            await process_message(message)


if __name__ == "__main__":
    asyncio.run(main())
