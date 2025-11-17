from typing import Dict, Any
import requests
from .base import BaseNode

class HTTPRequestNode(BaseNode):
    """
    HTTP Request Node
    
    Makes HTTP requests to external APIs.
    
    Configuration:
    - url: Target URL
    - method: HTTP method (GET, POST, PUT, DELETE)
    - headers: Request headers (JSON object)
    - body: Request body (for POST/PUT)
    - timeout: Request timeout in seconds
    """
    
    async def execute(self, input_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        url = config.get("url", "")
        method = config.get("method", "GET").upper()
        headers = config.get("headers", {})
        body = config.get("body", {})
        timeout = config.get("timeout", 30)
        
        # Replace variables in URL and body with input data
        url = self._replace_variables(url, input_data)
        if isinstance(body, dict):
            body = {k: self._replace_variables(str(v), input_data) for k, v in body.items()}
        
        try:
            if method == "GET":
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == "POST":
                response = requests.post(url, json=body, headers=headers, timeout=timeout)
            elif method == "PUT":
                response = requests.put(url, json=body, headers=headers, timeout=timeout)
            elif method == "DELETE":
                response = requests.delete(url, headers=headers, timeout=timeout)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            return {
                "success": True,
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "body": response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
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
                "url": {
                    "type": "string",
                    "title": "URL",
                    "description": "Target URL (use {{variable}} for dynamic values)"
                },
                "method": {
                    "type": "string",
                    "enum": ["GET", "POST", "PUT", "DELETE"],
                    "default": "GET",
                    "title": "HTTP Method"
                },
                "headers": {
                    "type": "object",
                    "title": "Headers",
                    "default": {}
                },
                "body": {
                    "type": "object",
                    "title": "Request Body",
                    "default": {}
                },
                "timeout": {
                    "type": "number",
                    "title": "Timeout (seconds)",
                    "default": 30
                }
            },
            "required": ["url", "method"]
        }
