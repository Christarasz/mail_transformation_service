"""
Email parser for .eml and .msg files
"""
import logging
import email
from email import policy
from email.parser import BytesParser
import extract_msg
from typing import Dict, Any

logger = logging.getLogger(__name__)


def parse_eml_file(file_path: str) -> Dict[str, Any]:
    """Parse .eml email file"""
    with open(file_path, 'rb') as f:
        msg = BytesParser(policy=policy.default).parse(f)
    
    email_data = {
        'subject': msg.get('Subject', ''),
        'from': msg.get('From', ''),
        'to': msg.get('To', ''),
        'date': msg.get('Date', ''),
        'body': '',
        'attachments': []
    }
    
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get('Content-Disposition', ''))
            
            if content_type == 'text/plain' and 'attachment' not in content_disposition:
                try:
                    body = part.get_payload(decode=True)
                    if body:
                        email_data['body'] += body.decode('utf-8', errors='ignore')
                except Exception as e:
                    logger.warning(f"Could not decode text part: {e}")
            
            elif 'attachment' in content_disposition or part.get_filename():
                filename = part.get_filename()
                if filename:
                    email_data['attachments'].append({
                        'filename': filename,
                        'content_type': content_type,
                        'data': part.get_payload(decode=True)
                    })
    else:
        try:
            body = msg.get_payload(decode=True)
            if body:
                email_data['body'] = body.decode('utf-8', errors='ignore')
        except Exception as e:
            logger.warning(f"Could not decode email body: {e}")
    
    return email_data


def parse_msg_file(file_path: str) -> Dict[str, Any]:
    """Parse .msg Outlook email file"""
    msg = extract_msg.Message(file_path)
    
    email_data = {
        'subject': msg.subject or '',
        'from': msg.sender or '',
        'to': msg.to or '',
        'date': str(msg.date) if msg.date else '',
        'body': msg.body or '',
        'attachments': []
    }
    
    for attachment in msg.attachments:
        email_data['attachments'].append({
            'filename': attachment.longFilename or attachment.shortFilename or 'unknown',
            'content_type': 'application/octet-stream',
            'data': attachment.data
        })
    
    msg.close()
    return email_data


def parse_email_file(file_path: str) -> Dict[str, Any]:
    """Parse email file (auto-detect .eml or .msg)"""
    if file_path.lower().endswith('.eml'):
        return parse_eml_file(file_path)
    elif file_path.lower().endswith('.msg'):
        return parse_msg_file(file_path)
    else:
        raise ValueError(f"Unsupported file format: {file_path}")
