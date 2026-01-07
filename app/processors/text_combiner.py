"""
Combine email parts into structured text format
"""
import logging
from typing import Dict, Any
from app.processors.file_extractors import extract_text_from_attachment

logger = logging.getLogger(__name__)


def combine_email_parts(email_data: Dict[str, Any]) -> str:
    """Combine email parts into structured text"""
    lines = []
    
    # Header
    lines.append("=" * 80)
    lines.append("EMAIL TRANSACTION")
    lines.append("=" * 80)
    lines.append(f"Subject: {email_data.get('subject', '')}")
    lines.append(f"From: {email_data.get('from', '')}")
    lines.append(f"To: {email_data.get('to', '')}")
    lines.append(f"Date: {email_data.get('date', '')}")
    
    attachments = email_data.get('attachments', [])
    if attachments:
        lines.append(f"Attachments: {len(attachments)}")
    
    # Email body
    lines.append("")
    lines.append("-" * 80)
    lines.append("EMAIL BODY")
    lines.append("-" * 80)
    body = email_data.get('body', '').strip()
    if body:
        lines.append(body)
    else:
        lines.append("[No email body]")
    
    # Process attachments
    if attachments:
        lines.append("")
        lines.append("-" * 80)
        lines.append("ATTACHMENTS")
        lines.append("-" * 80)
        
        for i, att in enumerate(attachments, 1):
            filename = att['filename']
            data = att['data']
            
            lines.append("")
            lines.append(f"--- Attachment {i}: {filename} ---")
            lines.append(f"Type: {att.get('content_type', 'unknown')}")
            lines.append(f"Size: {len(data)} bytes")
            
            extracted_text = extract_text_from_attachment(filename, data)
            if extracted_text:
                lines.append(f"Status: text_extracted")
                lines.append("")
                lines.append(extracted_text)
            else:
                lines.append(f"Status: no_text_extracted")
    
    return "\n".join(lines)
