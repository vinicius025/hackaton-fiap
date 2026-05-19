import json
import logging
import os
import aio_pika

logger = logging.getLogger(__name__)
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/")


async def publish_diagram(analysis_id: str, file_path: str, content_type: str):
    """Publica uma mensagem na fila para o serviço de processamento."""
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    async with connection:
        channel = await connection.channel()
        await channel.declare_queue("diagrams.pending", durable=True)

        message = aio_pika.Message(
            body=json.dumps({
                "analysis_id": analysis_id,
                "file_path": file_path,
                "content_type": content_type,
            }).encode(),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )
        await channel.default_exchange.publish(message, routing_key="diagrams.pending")
        logger.info(f"Mensagem publicada na fila: {analysis_id}")
