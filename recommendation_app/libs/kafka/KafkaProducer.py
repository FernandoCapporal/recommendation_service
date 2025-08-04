from aiokafka import AIOKafkaProducer
from recommendation_app.application.settings import Settings
import logging
from json import dumps

settings = Settings()


class KafkaProducer:
    def __init__(self):
        self.kafka_host = settings.RECOMMENDATION_SERVICE_KAFKA_HOST
        self.kafka_port = settings.RECOMMENDATION_SERVICE_KAFKA_PORT
        self.kafka_server = f'{self.kafka_host}:{self.kafka_port}'
        self.kafka_producer_server = self.kafka_server
        self.producer = None
        self.producer_id = settings.KAFKA_PRODUCER_ID

    async def start(self):
        self.producer = AIOKafkaProducer(bootstrap_servers=self.kafka_producer_server,
                                         client_id=self.producer_id,
                                         value_serializer=lambda x: dumps(x).encode('utf-8'),
                                         key_serializer=lambda x: dumps(x).encode('utf-8'))
        await self.producer.start()

    async def send_message(self, topic, data, key=None):
        if isinstance(data, list):
            keys = key if isinstance(key, list) else [key] * len(data)
            for msg, k in zip(data, keys):
                await self.build_message(topic, msg, k)
        else:
            await self.build_message(topic, data, key)

    async def build_message(self, topic, message, key):
        try:
            await self.producer.send(topic, message, key=key)
        except Exception as error:
            logging.error(error)

    async def stop(self):
        await self.producer.stop()

    async def restart(self):
        await self.stop()
        await self.start()
