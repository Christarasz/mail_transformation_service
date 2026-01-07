"""
Kafka service for publishing transformation results
"""
import json
import logging
import uuid
from datetime import datetime, timezone
from kafka import KafkaProducer
from kafka.errors import KafkaError

from app.models import TransformationMessage, TransformationData, MessageMetadata
from config.settings import settings

logger = logging.getLogger(__name__)


class KafkaService:
    """Service for publishing to Kafka"""
    
    def __init__(self):
        self.producer = None
        self._setup_producer()
    
    def _setup_producer(self):
        """Initialize Kafka producer"""
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=settings.kafka_bootstrap_servers,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                acks='all',
                retries=3
            )
            logger.info("✓ Kafka producer initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Kafka producer: {e}")
            raise
    
    def publish_transformation(self, input_text: str, transformation: str) -> dict:
        """
        Publish transformation result to Kafka
        
        Args:
            input_text: Original email body
            transformation: Transformed structured text
            
        Returns:
            Dictionary with transaction_id and message_id
        """
        try:
            # Generate IDs
            transaction_id = f"txn_{uuid.uuid4()}"
            message_id = f"msg_{uuid.uuid4()}"
            timestamp = datetime.now(timezone.utc).isoformat()
            
            # Create metadata
            metadata = MessageMetadata(
                message_id=message_id,
                transaction_id=transaction_id,
                timestamp=timestamp,
                message_type="transformation_result",
                service="email-transformation-service",
                version="1.0.0"
            )
            
            # Create data
            data = TransformationData(
                transaction_id=transaction_id,
                input_text=input_text,
                transformation=transformation,
                status="success"
            )
            
            # Create complete message
            message = TransformationMessage(metadata=metadata, data=data)
            
            # Publish to Kafka
            future = self.producer.send(
                settings.kafka_topic,
                value=message.model_dump()
            )
            
            # Wait for confirmation
            record_metadata = future.get(timeout=10)
            
            logger.info(
                f"✓ Published to {record_metadata.topic} "
                f"[partition {record_metadata.partition}, offset {record_metadata.offset}]"
            )
            
            return {
                "transaction_id": transaction_id,
                "message_id": message_id,
                "timestamp": timestamp,
                "topic": settings.kafka_topic
            }
            
        except KafkaError as e:
            logger.error(f"Kafka error: {e}", exc_info=True)
            raise
        except Exception as e:
            logger.error(f"Error publishing to Kafka: {e}", exc_info=True)
            raise
    
    def close(self):
        """Close Kafka producer"""
        if self.producer:
            self.producer.close()
            logger.info("Kafka producer closed")


# Global instance
kafka_service = KafkaService()
