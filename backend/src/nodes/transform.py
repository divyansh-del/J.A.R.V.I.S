from typing import Dict, Any
from .base import BaseNode
import json

class TransformNode(BaseNode):
    """
    Transform Node
    
    Transforms data using Python code or simple transformations.
    
    Configuration:
    - transform_type: Type of transformation (python, json_path, template)
    - code: Python code to execute (for python type)
    - template: Template string with {{variables}} (for template type)
    - json_path: JSON path expression (for json_path type)
    """
    
    async def execute(self, input_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        transform_type = config.get("transform_type", "template")
        
        try:
            if transform_type == "python":
                return await self._execute_python(input_data, config)
            elif transform_type == "template":
                return await self._execute_template(input_data, config)
            elif transform_type == "json_path":
                return await self._execute_json_path(input_data, config)
            else:
                raise ValueError(f"Unknown transform type: {transform_type}")
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _execute_python(self, input_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Python code transformation."""
        code = config.get("code", "")
        
        # Create a safe execution environment
        safe_globals = {
            "input_data": input_data,
            "json": json,
            "len": len,
            "str": str,
            "int": int,
            "float": float,
            "list": list,
            "dict": dict,
        }
        
        local_vars = {}
        exec(code, safe_globals, local_vars)
        
        # Get the result (should be assigned to 'output' variable)
        output = local_vars.get("output", input_data)
        
        return {
            "success": True,
            "output": output
        }
    
    async def _execute_template(self, input_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute template transformation."""
        template = config.get("template", "")
        result = self._replace_variables(template, input_data)
        
        return {
            "success": True,
            "output": result
        }
    
    async def _execute_json_path(self, input_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute JSON path transformation."""
        json_path = config.get("json_path", "")
        
        # Simple JSON path implementation (supports dot notation)
        keys = json_path.split('.')
        value = input_data
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
            else:
                value = None
                break
        
        return {
            "success": True,
            "output": value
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
                "transform_type": {
                    "type": "string",
                    "enum": ["python", "template", "json_path"],
                    "default": "template",
                    "title": "Transform Type"
                },
                "code": {
                    "type": "string",
                    "title": "Python Code",
                    "description": "Python code (assign result to 'output' variable)"
                },
                "template": {
                    "type": "string",
                    "title": "Template",
                    "description": "Template string with {{variables}}"
                },
                "json_path": {
                    "type": "string",
                    "title": "JSON Path",
                    "description": "JSON path expression (e.g., 'user.email')"
                }
            },
            "required": ["transform_type"]
        }
