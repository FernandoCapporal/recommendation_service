from aiokafka import AIOKafkaConsumer, TopicPartition
from datetime import datetime, timedelta
from aiokafka.abc import ConsumerRebalanceListener
from recommendation_app.application.settings import Settings
import logging
import json

settings = Settings()


class KafkaConsumer:
    def __init__(self, topic, consumer_group=settings.KAFKA_CONSUMER_GROUP, internal_consumer=False):
        self.topic = topic
        self.kafka_host = settings.RECOMMENDATION_SERVICE_KAFKA_HOST
        self.kafka_port = settings.RECOMMENDATION_SERVICE_KAFKA_PORT
        self.kafka_server = f'{self.kafka_host}:{self.kafka_port}'
        self.consumer = None
        self.consumer_group = consumer_group

    def forgiving_json_deserializer(self, v):
        try:
            return json.loads(v.decode('utf-8'))
        except Exception as error:
            logging.error(error)
            return None

    async def start(self):
        self.consumer = AIOKafkaConsumer(bootstrap_servers=self.kafka_server,
                                         group_id=self.consumer_group,
                                         value_deserializer=self.forgiving_json_deserializer,
                                         rebalance_timeout_ms=1000 * 60,
                                         session_timeout_ms=1000 * 60,
                                         max_poll_interval_ms=1000 * 600,
                                         connections_max_idle_ms=None,
                                         auto_offset_reset='latest')
        await self.consumer.start()
        self.consumer.subscribe([self.topic])

    async def stop(self):
        await self.consumer.stop()

    async def restart(self):
        await self.stop()
        await self.start()