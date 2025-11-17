"""
Node implementations for the automation builder.

Each node type has an execute method that takes input data and returns output data.
Nodes can be chained together to create automation flows.
"""

from .base import BaseNode
from .webhook import WebhookNode
from .http_request import HTTPRequestNode
from .scheduler import SchedulerNode
from .ai_llm import AILLMNode
from .email import EmailNode
from .google_sheets import GoogleSheetsNode
from .conditional import ConditionalNode
from .transform import TransformNode
from .logger import LoggerNode
from .whatsapp import WhatsAppNode

# Node registry
NODE_REGISTRY = {
    "webhook": WebhookNode,
    "http_request": HTTPRequestNode,
    "scheduler": SchedulerNode,
    "ai_llm": AILLMNode,
    "email": EmailNode,
    "google_sheets": GoogleSheetsNode,
    "conditional": ConditionalNode,
    "transform": TransformNode,
    "logger": LoggerNode,
    "whatsapp": WhatsAppNode,
}

def get_node(node_type: str) -> BaseNode:
    """Get a node instance by type."""
    node_class = NODE_REGISTRY.get(node_type)
    if not node_class:
        raise ValueError(f"Unknown node type: {node_type}")
    return node_class()
