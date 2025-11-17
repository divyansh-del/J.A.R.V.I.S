from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..schemas import AIGenerateFlowRequest, AIExplainFlowRequest
from ..auth import get_current_user
from ..config import settings
import os

router = APIRouter(prefix="/ai", tags=["ai"])

@router.post("/generate-flow")
async def generate_flow(
    request: AIGenerateFlowRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate a flow from natural language description."""
    prompt = request.prompt
    
    # Check if OpenAI API key is available
    api_key = settings.OPENAI_API_KEY
    
    if api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            
            system_prompt = """You are an automation flow generator. Generate a JSON flow definition based on the user's description.
            
The flow should have this structure:
{
  "nodes": [
    {
      "id": "node_1",
      "type": "webhook|http_request|scheduler|ai_llm|email|google_sheets|conditional|transform|logger|whatsapp",
      "position": {"x": 100, "y": 100},
      "data": {
        "label": "Node Label",
        "config": {
          // Node-specific configuration
        }
      }
    }
  ],
  "edges": [
    {
      "id": "edge_1",
      "source": "node_1",
      "target": "node_2"
    }
  ]
}

Available node types:
- webhook: Receives HTTP requests
- http_request: Makes HTTP requests
- scheduler: Triggers on schedule
- ai_llm: Calls AI/LLM
- email: Sends emails
- google_sheets: Reads/writes Google Sheets
- conditional: Evaluates conditions
- transform: Transforms data
- logger: Logs data
- whatsapp: Sends WhatsApp messages

Return ONLY the JSON, no explanation."""
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            import json
            flow_json = response.choices[0].message.content
            
            # Try to parse JSON
            try:
                flow_data = json.loads(flow_json)
            except:
                # Extract JSON from markdown code blocks if present
                import re
                json_match = re.search(r'```(?:json)?\s*(\{.*\})\s*```', flow_json, re.DOTALL)
                if json_match:
                    flow_data = json.loads(json_match.group(1))
                else:
                    flow_data = {"nodes": [], "edges": []}
            
            return {
                "success": True,
                "flow_data": flow_data,
                "model": "gpt-3.5-turbo"
            }
            
        except Exception as e:
            # Fall back to mock
            return _generate_mock_flow(prompt)
    else:
        # Use mock generator
        return _generate_mock_flow(prompt)

@router.post("/explain-flow")
async def explain_flow(
    request: AIExplainFlowRequest,
    current_user: User = Depends(get_current_user)
):
    """Explain a flow in natural language."""
    flow_data = request.flow_data
    
    # Check if OpenAI API key is available
    api_key = settings.OPENAI_API_KEY
    
    if api_key:
        try:
            from openai import OpenAI
            import json
            
            client = OpenAI(api_key=api_key)
            
            system_prompt = """You are an automation flow explainer. Explain the given flow in simple, natural language.
Focus on what the flow does, when it triggers, and what actions it performs."""
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Explain this flow: {json.dumps(flow_data)}"}
                ],
                temperature=0.7
            )
            
            explanation = response.choices[0].message.content
            
            return {
                "success": True,
                "explanation": explanation,
                "model": "gpt-3.5-turbo"
            }
            
        except Exception as e:
            return _explain_mock_flow(flow_data)
    else:
        return _explain_mock_flow(flow_data)

def _generate_mock_flow(prompt: str):
    """Generate a mock flow based on keywords in prompt."""
    nodes = []
    edges = []
    
    # Simple keyword-based flow generation
    if "webhook" in prompt.lower() or "order" in prompt.lower():
        nodes.append({
            "id": "node_1",
            "type": "webhook",
            "position": {"x": 100, "y": 100},
            "data": {
                "label": "Webhook Trigger",
                "config": {"method": "POST"}
            }
        })
    else:
        nodes.append({
            "id": "node_1",
            "type": "scheduler",
            "position": {"x": 100, "y": 100},
            "data": {
                "label": "Daily Trigger",
                "config": {"schedule_type": "daily", "time": "09:00"}
            }
        })
    
    if "whatsapp" in prompt.lower() or "notification" in prompt.lower():
        nodes.append({
            "id": "node_2",
            "type": "whatsapp",
            "position": {"x": 300, "y": 100},
            "data": {
                "label": "Send WhatsApp",
                "config": {
                    "to": "+1234567890",
                    "message": "New notification: {{body.message}}"
                }
            }
        })
        edges.append({"id": "edge_1", "source": "node_1", "target": "node_2"})
    
    if "sheet" in prompt.lower() or "google" in prompt.lower():
        node_id = f"node_{len(nodes) + 1}"
        nodes.append({
            "id": node_id,
            "type": "google_sheets",
            "position": {"x": 300, "y": 200},
            "data": {
                "label": "Add to Sheet",
                "config": {
                    "action": "write",
                    "spreadsheet_id": "your_spreadsheet_id",
                    "sheet_name": "Sheet1"
                }
            }
        })
        edges.append({"id": f"edge_{len(edges) + 1}", "source": nodes[0]["id"], "target": node_id})
    
    if "email" in prompt.lower() or "gmail" in prompt.lower():
        node_id = f"node_{len(nodes) + 1}"
        nodes.append({
            "id": node_id,
            "type": "email",
            "position": {"x": 300, "y": 300},
            "data": {
                "label": "Send Email",
                "config": {
                    "to": "user@example.com",
                    "subject": "Notification",
                    "body": "{{body.message}}"
                }
            }
        })
        edges.append({"id": f"edge_{len(edges) + 1}", "source": nodes[0]["id"], "target": node_id})
    
    # Add logger at the end
    logger_id = f"node_{len(nodes) + 1}"
    nodes.append({
        "id": logger_id,
        "type": "logger",
        "position": {"x": 500, "y": 100},
        "data": {
            "label": "Log Result",
            "config": {
                "message": "Flow completed",
                "log_level": "info"
            }
        }
    })
    
    if len(nodes) > 1:
        edges.append({"id": f"edge_{len(edges) + 1}", "source": nodes[-2]["id"], "target": logger_id})
    
    return {
        "success": True,
        "flow_data": {"nodes": nodes, "edges": edges},
        "model": "mock",
        "note": "Using mock flow generator - set OPENAI_API_KEY for AI-powered generation"
    }

def _explain_mock_flow(flow_data):
    """Generate a mock explanation."""
    nodes = flow_data.get("nodes", [])
    
    if not nodes:
        explanation = "This flow is empty."
    else:
        trigger = nodes[0]
        explanation = f"This flow starts with a {trigger.get('type', 'trigger')} "
        
        if len(nodes) > 1:
            explanation += f"and then performs {len(nodes) - 1} action(s): "
            actions = [node.get('type', 'action') for node in nodes[1:]]
            explanation += ", ".join(actions) + "."
        else:
            explanation += "with no additional actions."
    
    return {
        "success": True,
        "explanation": explanation,
        "model": "mock",
        "note": "Using mock explanation - set OPENAI_API_KEY for AI-powered explanations"
    }
