"""
Text extraction from various file types
"""
import logging
import io
from typing import Optional
import PyPDF2

logger = logging.getLogger(__name__)


def extract_from_pdf(data: bytes) -> str:
    """Extract text from PDF"""
    try:
        pdf_file = io.BytesIO(data)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text.strip()
    except Exception as e:
        logger.error(f"PDF extraction failed: {e}")
        return ""


def extract_from_text(data: bytes) -> str:
    """Extract text from plain text file"""
    try:
        return data.decode('utf-8', errors='ignore').strip()
    except Exception as e:
        logger.error(f"Text extraction failed: {e}")
        return ""


def extract_text_from_attachment(filename: str, data: bytes) -> Optional[str]:
    """Extract text from attachment based on file type"""
    filename_lower = filename.lower()
    
    try:
        if filename_lower.endswith('.pdf'):
            return extract_from_pdf(data)
        elif filename_lower.endswith(('.txt', '.csv', '.log')):
            return extract_from_text(data)
        else:
            logger.info(f"Unsupported file type: {filename}")
            return None
    except Exception as e:
        logger.error(f"Error extracting text from {filename}: {e}")
        return None
