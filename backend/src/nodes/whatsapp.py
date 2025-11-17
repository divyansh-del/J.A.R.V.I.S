from typing import Dict, Any
from .base import BaseNode

class WhatsAppNode(BaseNode):
    """
    WhatsApp Node (Stub Implementation)
    
    Sends WhatsApp messages via WhatsApp Business API.
    This is a stub - implement with Twilio, WhatsApp Business API, or similar.
    
    Configuration:
    - to: Recipient phone number (with country code)
    - message: Message text
    - media_url: Optional media URL (image, video, etc.)
    """
    
    async def execute(self, input_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        to = config.get("to", "")
        message = config.get("message", "")
        media_url = config.get("media_url", "")
        
        # Replace variables
        to = self._replace_variables(to, input_data)
        message = self._replace_variables(message, input_data)
        media_url = self._replace_variables(media_url, input_data)
        
        # TODO: Implement actual WhatsApp API integration
        # For now, just log the message
        print(f"[WHATSAPP STUB] Sending WhatsApp message:")
        print(f"  To: {to}")
        print(f"  Message: {message}")
        if media_url:
            print(f"  Media: {media_url}")
        
        return {
            "success": True,
            "message": "WhatsApp message sent (stub implementation)",
            "to": to,
            "text": message,
            "media_url": media_url if media_url else None,
            "note": "This is a stub - implement with Twilio or WhatsApp Business API"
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
                    "description": "Recipient phone number with country code (e.g., +1234567890)"
                },
                "message": {
                    "type": "string",
                    "title": "Message",
                    "description": "Message text (use {{variable}} for dynamic values)"
                },
                "media_url": {
                    "type": "string",
                    "title": "Media URL",
                    "description": "Optional media URL (image, video, etc.)"
                }
            },
            "required": ["to", "message"]
        }
