from typing import Dict, Any
from datetime import datetime
from .base import BaseNode

class LoggerNode(BaseNode):
    """
    Logger Node
    
    Logs data for debugging and monitoring.
    
    Configuration:
    - message: Message to log (supports {{variables}})
    - log_level: Log level (info, warning, error, debug)
    - include_input: Whether to include full input data in log
    """
    
    async def execute(self, input_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        message = config.get("message", "")
        log_level = config.get("log_level", "info")
        include_input = config.get("include_input", True)
        
        # Replace variables in message
        message = self._replace_variables(message, input_data)
        
        # Create log entry
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": log_level,
            "message": message,
        }
        
        if include_input:
            log_entry["input_data"] = input_data
        
        # Print to console (in production, send to logging service)
        print(f"[{log_level.upper()}] {message}")
        if include_input:
            print(f"  Input: {input_data}")
        
        return {
            "success": True,
            "log_entry": log_entry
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
                "message": {
                    "type": "string",
                    "title": "Message",
                    "description": "Message to log (use {{variable}} for dynamic values)"
                },
                "log_level": {
                    "type": "string",
                    "enum": ["debug", "info", "warning", "error"],
                    "default": "info",
                    "title": "Log Level"
                },
                "include_input": {
                    "type": "boolean",
                    "title": "Include Input Data",
                    "default": True
                }
            },
            "required": ["message"]
        }
