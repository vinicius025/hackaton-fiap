import json
import logging
import os
import uuid
import aio_pika
from models import Report, Session

logger = logging.getLogger(__name__)
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/")


def save_report(data: dict):
    """Salva o relatório recebido da fila no banco de dados."""
    with Session() as session:
        report = Report(
            id=str(uuid.uuid4()),
            analysis_id=data["analysis_id"],
            resumo=data.get("resumo", ""),
            componentes=json.dumps(data.get("componentes", [])),
            riscos=json.dumps(data.get("riscos", [])),
            recomendacoes=json.dumps(data.get("recomendacoes", [])),
        )
        session.merge(report)
        session.commit()
        logger.info(f"Relatório salvo: {data['analysis_id']}")


async def start_consumer():
    """Fica escutando a fila e salva os relatórios que chegam."""
    logger.info("Aguardando relatórios na fila...")
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    channel    = await connection.channel()
    await channel.set_qos(prefetch_count=1)
    queue = await channel.declare_queue("diagrams.analyzed", durable=True)

    async with queue.iterator() as it:
        async for message in it:
            async with message.process():
                try:
                    data = json.loads(message.body)
                    save_report(data)
                except Exception as e:
                    logger.error(f"Erro ao salvar relatório: {e}")
