from typing import Dict, Any, List
from datetime import datetime
from ..nodes import get_node

class FlowExecutor:
    """
    Executes automation flows by processing nodes in order.
    """
    
    def __init__(self):
        self.execution_log = []
    
    async def execute_flow(
        self,
        flow_data: Dict[str, Any],
        trigger_data: Dict[str, Any],
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """
        Execute a flow with given trigger data.
        
        Args:
            flow_data: Flow definition with nodes and edges
            trigger_data: Data from the trigger
            max_retries: Maximum number of retries for failed nodes
            
        Returns:
            Execution result with logs
        """
        self.execution_log = []
        nodes = flow_data.get("nodes", [])
        edges = flow_data.get("edges", [])
        
        # Build execution order
        execution_order = self._build_execution_order(nodes, edges)
        
        # Execute nodes in order
        context = {"trigger": trigger_data}
        
        for node_id in execution_order:
            node = self._find_node(nodes, node_id)
            if not node:
                continue
            
            # Execute node with retries
            retry_count = 0
            success = False
            result = None
            error = None
            
            while retry_count <= max_retries and not success:
                try:
                    result = await self._execute_node(node, context)
                    success = True
                    
                    # Add result to context for next nodes
                    context[node_id] = result
                    
                    # Log success
                    self.execution_log.append({
                        "node_id": node_id,
                        "node_type": node.get("type"),
                        "node_label": node.get("data", {}).get("label", ""),
                        "status": "success",
                        "result": result,
                        "retry_count": retry_count,
                        "timestamp": datetime.utcnow().isoformat()
                    })
                    
                except Exception as e:
                    error = str(e)
                    retry_count += 1
                    
                    if retry_count > max_retries:
                        # Log failure
                        self.execution_log.append({
                            "node_id": node_id,
                            "node_type": node.get("type"),
                            "node_label": node.get("data", {}).get("label", ""),
                            "status": "failed",
                            "error": error,
                            "retry_count": retry_count - 1,
                            "timestamp": datetime.utcnow().isoformat()
                        })
                        
                        # Stop execution on failure
                        return {
                            "success": False,
                            "error": f"Node {node_id} failed after {max_retries} retries: {error}",
                            "execution_log": self.execution_log,
                            "context": context
                        }
        
        return {
            "success": True,
            "execution_log": self.execution_log,
            "context": context
        }
    
    async def _execute_node(self, node: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a single node."""
        node_type = node.get("type")
        node_config = node.get("data", {}).get("config", {})
        
        # Get node implementation
        node_instance = get_node(node_type)
        
        # Execute node
        result = await node_instance.execute(context, node_config)
        
        return result
    
    def _build_execution_order(self, nodes: List[Dict[str, Any]], edges: List[Dict[str, Any]]) -> List[str]:
        """
        Build execution order using topological sort.
        """
        # Build adjacency list
        graph = {node["id"]: [] for node in nodes}
        in_degree = {node["id"]: 0 for node in nodes}
        
        for edge in edges:
            source = edge.get("source")
            target = edge.get("target")
            if source and target:
                graph[source].append(target)
                in_degree[target] += 1
        
        # Find nodes with no incoming edges (triggers)
        queue = [node_id for node_id, degree in in_degree.items() if degree == 0]
        execution_order = []
        
        while queue:
            node_id = queue.pop(0)
            execution_order.append(node_id)
            
            # Reduce in-degree for neighbors
            for neighbor in graph[node_id]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        return execution_order
    
    def _find_node(self, nodes: List[Dict[str, Any]], node_id: str) -> Dict[str, Any]:
        """Find a node by ID."""
        for node in nodes:
            if node["id"] == node_id:
                return node
        return None
