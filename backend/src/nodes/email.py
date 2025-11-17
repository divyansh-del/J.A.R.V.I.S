from typing import Dict, Any
from .base import BaseNode

class EmailNode(BaseNode):
    """
    Email Node (Stub Implementation)
    
    Sends emails via SMTP or email service API.
    This is a stub - implement with your preferred email service.
    
    Configuration:
    - to: Recipient email address
    - subject: Email subject
    - body: Email body (supports HTML)
    - from_email: Sender email address
    """
    
    async def execute(self, input_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        to = config.get("to", "")
        subject = config.get("subject", "")
        body = config.get("body", "")
        from_email = config.get("from_email", "noreply@automation.com")
        
        # Replace variables
        to = self._replace_variables(to, input_data)
        subject = self._replace_variables(subject, input_data)
        body = self._replace_variables(body, input_data)
        
        # TODO: Implement actual email sending
        # For now, just log the email
        print(f"[EMAIL STUB] Sending email:")
        print(f"  From: {from_email}")
        print(f"  To: {to}")
        print(f"  Subject: {subject}")
        print(f"  Body: {body[:100]}...")
        
        return {
            "success": True,
            "message": "Email sent (stub implementation)",
            "to": to,
            "subject": subject,
            "note": "This is a stub - implement with SMTP or email service API"
        }
    
    def _replace_variables(self, text: str, data: Dict[str, Any]) -> str:
        """Replace {{variable}} placeholders with actual values."""
        import re
        pattern = r'\{\{([^}]+)\}\}'
        
        def replacer(match):
            key = match.group(1).strip()
            keys = key.split('.')
            value = data
            for k in keys:
                if isinstance(value, dict):
                    value = value.get(k, match.group(0))
                else:
                    return match.group(0)
            return str(value)
        
        return re.sub(pattern, replacer, text)
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "to": {
                    "type": "string",
                    "title": "To",
                    "description": "Recipient email address"
                },
                "subject": {
                    "type": "string",
                    "title": "Subject"
                },
                "body": {
                    "type": "string",
                    "title": "Body",
                    "description": "Email body (supports HTML)"
                },
                "from_email": {
                    "type": "string",
                    "title": "From",
                    "default": "noreply@automation.com"
                }
            },
            "required": ["to", "subject", "body"]
        }
