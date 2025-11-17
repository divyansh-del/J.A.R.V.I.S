from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class BaseNode(ABC):
    """
    Base class for all node types.
    
    Each node must implement the execute method which processes input data
    and returns output data.
    """
    
    def __init__(self):
        self.node_type = self.__class__.__name__.replace("Node", "").lower()
    
    @abstractmethod
    async def execute(self, input_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the node with given input data and configuration.
        
        Args:
            input_data: Data from previous nodes or trigger
            config: Node-specific configuration from the flow
            
        Returns:
            Dictionary containing the output data
            
        Raises:
            Exception: If execution fails
        """
        pass
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """
        Validate node configuration.
        
        Args:
            config: Node configuration to validate
            
        Returns:
            True if valid, raises exception otherwise
        """
        return True
    
    def get_schema(self) -> Dict[str, Any]:
        """
        Get the configuration schema for this node type.
        Used by the frontend to render the configuration form.
        
        Returns:
            JSON schema describing the configuration options
        """
        return {
            "type": "object",
            "properties": {},
            "required": []
        }
