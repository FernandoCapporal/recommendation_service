from pydantic import BaseSettings


class Settings(BaseSettings):
    # CONFIGS
    APPLICATION_ID: str = 'recommendation_service'
    BASE_PATH: str = f"/api/{APPLICATION_ID}"
    VERSION: str = "1.0.0"
    TIMEZONE: str = "UTC"
    PORT: int = 8081
    LOCAL_HOST = 'http://localhost'
    API_KEY: str = 'api_key'

    # KAFKA
    RECOMMENDATION_SERVICE_KAFKA_HOST: str = 'kafkacluster.dev.planea.com'
    RECOMMENDATION_SERVICE_KAFKA_PORT: str = '9092'
    KAFKA_CONSUMER_GROUP: str = 'recommendation-service-consumer'
    KAFKA_PRODUCER_ID: str = 'recommendation-service-producer'
    EVENT_EMBEDDINGS_TOPIC: str = 'planea_event_embeddings'

    class Config:
        case_sensitive = False
        env_file = '.env'
        env_file_encoding = 'utf-8'
