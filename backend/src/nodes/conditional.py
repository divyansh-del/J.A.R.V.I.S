from typing import Dict, Any
from .base import BaseNode

class ConditionalNode(BaseNode):
    """
    Conditional Node
    
    Evaluates a condition and routes the flow accordingly.
    
    Configuration:
    - condition_type: Type of condition (equals, not_equals, contains, greater_than, less_than, exists)
    - field: Field to check (use dot notation for nested fields)
    - value: Value to compare against
    - operator: Logical operator for multiple conditions (and, or)
    """
    
    async def execute(self, input_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        condition_type = config.get("condition_type", "equals")
        field = config.get("field", "")
        expected_value = config.get("value", "")
        
        # Get the actual value from input data
        actual_value = self._get_nested_value(input_data, field)
        
        # Evaluate condition
        result = self._evaluate_condition(condition_type, actual_value, expected_value)
        
        return {
            "success": True,
            "condition_met": result,
            "field": field,
            "actual_value": actual_value,
            "expected_value": expected_value,
            "condition_type": condition_type
        }
    
    def _get_nested_value(self, data: Dict[str, Any], field: str) -> Any:
        """Get value from nested dictionary using dot notation."""
        keys = field.split('.')
        value = data
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
            else:
                return None
        return value
    
    def _evaluate_condition(self, condition_type: str, actual: Any, expected: Any) -> bool:
        """Evaluate the condition."""
        if condition_type == "equals":
            return str(actual) == str(expected)
        elif condition_type == "not_equals":
            return str(actual) != str(expected)
        elif condition_type == "contains":
            return str(expected) in str(actual)
        elif condition_type == "greater_than":
            try:
                return float(actual) > float(expected)
            except (ValueError, TypeError):
                return False
        elif condition_type == "less_than":
            try:
                return float(actual) < float(expected)
            except (ValueError, TypeError):
                return False
        elif condition_type == "exists":
            return actual is not None
        else:
            return False
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "condition_type": {
                    "type": "string",
                    "enum": ["equals", "not_equals", "contains", "greater_than", "less_than", "exists"],
                    "default": "equals",
                    "title": "Condition Type"
                },
                "field": {
                    "type": "string",
                    "title": "Field",
                    "description": "Field to check (use dot notation for nested fields, e.g., 'user.email')"
                },
                "value": {
                    "type": "string",
                    "title": "Value",
                    "description": "Value to compare against"
                }
            },
            "required": ["condition_type", "field"]
        }
