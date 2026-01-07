"""
FastAPI application for email transformation service
"""
import logging
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import PlainTextResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
import tempfile
import os

from app.processors.email_parser import parse_email_file
from app.processors.text_combiner import combine_email_parts
from app.services.kafka_service import kafka_service
from app.models import TransformationResponse
from config.settings import settings

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Email Transformation Service",
    description="Transform email files (.eml/.msg) into structured text for LLM processing",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "email-transformation-service",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "transform": "POST /transform - Transform email and return text",
            "transform_and_publish": "POST /transform-and-publish - Transform and publish to Kafka",
            "download": "POST /download - Transform and download as .txt file",
            "health": "GET /health - Health check"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "email-transformation-service",
        "version": "1.0.0"
    }


@app.post("/transform", response_class=PlainTextResponse)
async def transform_email(email_file: UploadFile = File(...)):
    """
    Transform email file to structured text
    Returns plain text
    """
    try:
        logger.info(f"Received file: {email_file.filename}")
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(email_file.filename)[1]) as tmp_file:
            content = await email_file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # Parse email
            logger.info("Parsing email...")
            email_data = parse_email_file(tmp_file_path)
            
            # Combine into structured text
            logger.info("Combining email parts...")
            structured_text = combine_email_parts(email_data)
            
            logger.info(f"✓ Transformation complete ({len(structured_text)} characters)")
            
            return structured_text
            
        finally:
            # Clean up temp file
            os.unlink(tmp_file_path)
    
    except Exception as e:
        logger.error(f"Error transforming email: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to transform email: {str(e)}")


@app.post("/transform-and-publish", response_model=TransformationResponse)
async def transform_and_publish(email_file: UploadFile = File(...)):
    """
    Transform email file and publish to Kafka
    Returns transformation result with Kafka metadata
    """
    try:
        logger.info(f"Received file: {email_file.filename}")
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(email_file.filename)[1]) as tmp_file:
            content = await email_file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # Parse email
            logger.info("Parsing email...")
            email_data = parse_email_file(tmp_file_path)
            
            # Combine into structured text
            logger.info("Combining email parts...")
            structured_text = combine_email_parts(email_data)
            
            # Get original email body for input_text
            input_text = email_data.get('body', '')
            
            # Publish to Kafka
            logger.info("Publishing to Kafka...")
            kafka_metadata = kafka_service.publish_transformation(
                input_text=input_text,
                transformation=structured_text
            )
            
            logger.info(f"✓ Published to Kafka: {kafka_metadata['transaction_id']}")
            
            # Create response
            response = TransformationResponse(
                transaction_id=kafka_metadata['transaction_id'],
                status="success",
                transformation_preview=structured_text[:500] + "..." if len(structured_text) > 500 else structured_text,
                kafka_metadata=kafka_metadata
            )
            
            return response
            
        finally:
            # Clean up temp file
            os.unlink(tmp_file_path)
    
    except Exception as e:
        logger.error(f"Error in transform and publish: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to process email: {str(e)}")


@app.post("/download")
async def download_transformation(email_file: UploadFile = File(...)):
    """
    Transform email and download as .txt file
    """
    try:
        logger.info(f"Received file for download: {email_file.filename}")
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(email_file.filename)[1]) as tmp_file:
            content = await email_file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # Parse email
            email_data = parse_email_file(tmp_file_path)
            
            # Combine into structured text
            structured_text = combine_email_parts(email_data)
            
            # Save to temp text file
            output_filename = os.path.splitext(email_file.filename)[0] + "_transformed.txt"
            with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as output_file:
                output_file.write(structured_text)
                output_path = output_file.name
            
            logger.info(f"✓ Transformation complete, returning file")
            
            return FileResponse(
                output_path,
                media_type='text/plain',
                filename=output_filename,
                headers={"Content-Disposition": f"attachment; filename={output_filename}"}
            )
            
        finally:
            # Clean up input temp file
            os.unlink(tmp_file_path)
    
    except Exception as e:
        logger.error(f"Error in download: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to process email: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    
    logger.info("=" * 80)
    logger.info("Starting Email Transformation Service")
    logger.info(f"Version: 1.0.0")
    logger.info(f"Port: {settings.service_port}")
    logger.info("=" * 80)
    
    uvicorn.run(
        app,
        host=settings.service_host,
        port=settings.service_port
    )
