# Email Transformation Service

Transform email files (.eml/.msg) into structured text format optimized for LLM processing and publish to Kafka for downstream classification and extraction.

## Features

- ✅ Parse .eml and .msg email files
- ✅ Extract text from 10+ attachment types (PDF, Word, Excel, images with OCR)
- ✅ Parallel attachment processing
- ✅ Kafka integration
- ✅ REST API

## Quick Start

```bash
# Install system dependencies (macOS)
brew install tesseract poppler

# Install Python dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Start Kafka
brew services start zookeeper
brew services start kafka

# Create topic
kafka-topics --create --topic transformation_results \
  --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1

# Run service
python -m app.main
```

Service runs on: **http://localhost:8002**

## API Endpoints

### Transform Email
```bash
curl -X POST "http://localhost:8002/transform" -F "email_file=@email.eml"
```

### Transform and Publish to Kafka
```bash
curl -X POST "http://localhost:8002/transform-and-publish" -F "email_file=@email.eml"
```

### Download as Text
```bash
curl -X POST "http://localhost:8002/download" -F "email_file=@email.eml" --output transformed.txt
```

## Output Format

```
================================================================================
EMAIL TRANSACTION
================================================================================
Subject: Insurance Claim
From: customer@example.com
To: claims@insurance.com
Date: Mon, 20 Dec 2024
Attachments: 2

--------------------------------------------------------------------------------
EMAIL BODY
--------------------------------------------------------------------------------
[Email body text here]

--------------------------------------------------------------------------------
ATTACHMENTS
--------------------------------------------------------------------------------
--- Attachment 1: document.pdf ---
[Extracted PDF text]

--- Attachment 2: photo.jpg ---
[OCR extracted text]
```

## Kafka Message Format

Published to `transformation_results` topic:

```json
{
  "metadata": {
    "message_id": "msg_xxx",
    "transaction_id": "txn_xxx",
    "timestamp": "2024-12-31T10:30:00Z",
    "message_type": "transformation_result",
    "service": "email-transformation-service",
    "version": "1.0.0"
  },
  "data": {
    "transaction_id": "txn_xxx",
    "input_text": "Original email body",
    "transformation": "Structured formatted text",
    "status": "success"
  }
}
```

## Supported Files

**Email**: .eml, .msg  
**Documents**: PDF, Word, Excel, PowerPoint  
**Images**: PNG, JPG (with OCR)  
**Text**: TXT, CSV

## Documentation

Swagger UI: http://localhost:8002/docs

## Version

1.0.0
