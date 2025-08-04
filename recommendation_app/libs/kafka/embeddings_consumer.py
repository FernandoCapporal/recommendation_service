import asyncio
import logging
import json
from recommendation_app.application.settings import Settings
from recommendation_app.capabilities.rag_store import RagStore
from recommendation_app.infrastructure.kafka_consumer import KafkaConsumer

settings = Settings()
logger = logging.getLogger(__name__)


class EmbeddingsConsumer:
    def __init__(self):
        self.consumer = KafkaConsumer(topic=settings.EVENT_EMBEDDINGS_TOPIC)
        self.rag_store = RagStore()

    def _build_event_text(self, event: dict) -> str:
        """
        Convierte el evento en una cadena descriptiva para embeddings.
        """
        name = event.get("name", "")
        description = event.get("description", "")
        location = event.get("location", "")
        schedule = json.dumps(event.get("schedule", {}))
        phone = event.get("phone", "")

        return f"Evento: {name}\nDescripción: {description}\nUbicación: {location}\nHorario: {schedule}\nTeléfono: {phone}"

    async def run(self):
        await self.consumer.start()
        logger.info("EmbeddingsConsumer started and listening to Kafka.")

        try:
            async for msg in self.consumer.consumer:
                if msg is None:
                    continue

                event_id = msg.get("eventId") or msg.get("event_id")
                text = self._build_event_text(msg)

                # Guardar en Chroma
                self.rag_store.add_event(
                    event_id=event_id,
                    text=text,
                    metadata={"raw_event": msg}
                )
                logger.info(f"Processed and stored embedding for event_id={event_id}")

        except Exception as e:
            logger.error(f"Error processing Kafka message: {e}")
        finally:
            await self.consumer.stop()
