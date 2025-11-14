# Phase 1: Email Simulation System
# Simulates email sending/receiving without real SMTP

from datetime import datetime
from typing import List, Dict, Optional
import json

class EmailSimulator:
    """Simulates email operations for demo purposes"""
    
    def __init__(self):
        self.sent_emails = []
        self.email_queue = []
        
    def send_email(self, 
                   from_addr: str,
                   to_addr: str, 
                   subject: str,
                   body: str,
                   message_id: str = None,
                   in_reply_to: str = None,
                   attachments: List[Dict] = None) -> Dict:
        """Simulate sending an email"""
        
        email = {
            'from': from_addr,
            'to': to_addr,
            'subject': subject,
            'body': body,
            'message_id': message_id or self._generate_message_id(),
            'in_reply_to': in_reply_to,
            'attachments': attachments or [],
            'sent_at': datetime.utcnow().isoformat(),
            'status': 'sent'
        }
        
        self.sent_emails.append(email)
        return email
    
    def receive_email(self,
                     from_addr: str,
                     to_addr: str,
                     subject: str,
                     body: str,
                     in_reply_to: str = None,
                     attachments: List[Dict] = None) -> Dict:
        """Simulate receiving an email"""
        
        email = {
            'from': from_addr,
            'to': to_addr,
            'subject': subject,
            'body': body,
            'message_id': self._generate_message_id(),
            'in_reply_to': in_reply_to,
            'attachments': attachments or [],
            'received_at': datetime.utcnow().isoformat(),
            'status': 'received'
        }
        
        self.email_queue.append(email)
        return email
    
    def _generate_message_id(self) -> str:
        """Generate a unique message ID"""
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
        return f"<{timestamp}@csirt.company.com>"
    
    def get_sent_emails(self, limit: int = 50) -> List[Dict]:
        """Get list of sent emails"""
        return self.sent_emails[-limit:]
    
    def get_email_queue(self) -> List[Dict]:
        """Get incoming email queue"""
        return self.email_queue.copy()
    
    def clear_queue(self):
        """Clear the email queue"""
        self.email_queue = []

# Global email simulator instance
email_sim = EmailSimulator()
