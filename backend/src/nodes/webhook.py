from typing import Dict, Any
from .base import BaseNode

class WebhookNode(BaseNode):
    """
    Webhook Trigger Node
    
    This node acts as a trigger that receives HTTP POST requests.
    The webhook URL is generated when the flow is saved.
    
    Configuration:
    - method: HTTP method (POST, GET, etc.)
    - response_type: Type of response to send back
    """
    
    async def execute(self, input_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Webhook nodes don't execute - they trigger the flow.
        This method just passes through the webhook data.
        """
        return {
            "success": True,
            "webhook_data": input_data,
            "headers": input_data.get("headers", {}),
            "body": input_data.get("body", {}),
            "query": input_data.get("query", {}),
        }
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "method": {
                    "type": "string",
                    "enum": ["POST", "GET", "PUT", "DELETE"],
                    "default": "POST",
                    "title": "HTTP Method"
                },
                "response_type": {
                    "type": "string",
                    "enum": ["json", "text"],
                    "default": "json",
                    "title": "Response Type"
                }
            },
            "required": ["method"]
        }
