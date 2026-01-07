"""
Pydantic models for email transformation service
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


class MessageMetadata(BaseModel):
    """Metadata for enriched messages"""
    message_id: str = Field(..., description="Kafka message ID")
    transaction_id: str = Field(..., description="Business transaction ID")
    timestamp: str = Field(..., description="ISO 8601 timestamp")
    message_type: str = Field(..., description="Type of message")
    service: str = Field(..., description="Source service name")
    version: str = Field(..., description="Service version")


class TransformationData(BaseModel):
    """Data section for transformation results"""
    transaction_id: str = Field(..., description="Business transaction ID")
    input_text: str = Field(..., description="Original email body text")
    transformation: str = Field(..., description="Transformed structured text")
    status: str = Field(..., description="Processing status (success/error)")


class TransformationMessage(BaseModel):
    """
    Complete message structure sent to Kafka.
    This is what actually gets published to the transformation_results topic.
    """
    metadata: MessageMetadata
    data: TransformationData


class TransformationResponse(BaseModel):
    """API response model"""
    transaction_id: str
    status: str
    transformation_preview: str = Field(..., description="First 500 chars of transformation")
    kafka_metadata: dict = Field(..., description="Kafka publish metadata")
