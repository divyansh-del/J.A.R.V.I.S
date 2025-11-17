from typing import Dict, Any
from .base import BaseNode
import os

class AILLMNode(BaseNode):
    """
    AI/LLM Node
    
    Calls an LLM (OpenAI GPT) to generate text based on a prompt.
    Falls back to mock responses if no API key is configured.
    
    Configuration:
    - prompt: The prompt template (use {{variable}} for dynamic values)
    - model: Model to use (gpt-3.5-turbo, gpt-4, etc.)
    - temperature: Creativity level (0-1)
    - max_tokens: Maximum response length
    """
    
    async def execute(self, input_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        prompt = config.get("prompt", "")
        model = config.get("model", "gpt-3.5-turbo")
        temperature = config.get("temperature", 0.7)
        max_tokens = config.get("max_tokens", 500)
        
        # Replace variables in prompt
        prompt = self._replace_variables(prompt, input_data)
        
        # Check if OpenAI API key is available
        api_key = os.getenv("OPENAI_API_KEY", "")
        
        if api_key:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=api_key)
                
                response = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                
                return {
                    "success": True,
                    "response": response.choices[0].message.content,
                    "model": model,
                    "usage": {
                        "prompt_tokens": response.usage.prompt_tokens,
                        "completion_tokens": response.usage.completion_tokens,
                        "total_tokens": response.usage.total_tokens
                    }
                }
            except Exception as e:
                return {
                    "success": False,
                    "error": f"OpenAI API error: {str(e)}",
                    "fallback": True,
                    "response": self._mock_response(prompt)
                }
        else:
            # Mock response when no API key
            return {
                "success": True,
                "response": self._mock_response(prompt),
                "model": "mock",
                "note": "Using mock response - set OPENAI_API_KEY for real AI"
            }
    
    def _mock_response(self, prompt: str) -> str:
        """Generate a mock AI response."""
        return f"[Mock AI Response] Based on your prompt: '{prompt[:50]}...', here is a generated response. This is a placeholder. Configure OPENAI_API_KEY for real AI responses."
    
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
                "prompt": {
                    "type": "string",
                    "title": "Prompt",
                    "description": "Use {{variable}} for dynamic values from previous nodes"
                },
                "model": {
                    "type": "string",
                    "enum": ["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo"],
                    "default": "gpt-3.5-turbo",
                    "title": "Model"
                },
                "temperature": {
                    "type": "number",
                    "title": "Temperature",
                    "default": 0.7,
                    "minimum": 0,
                    "maximum": 1
                },
                "max_tokens": {
                    "type": "number",
                    "title": "Max Tokens",
                    "default": 500
                }
            },
            "required": ["prompt"]
        }
