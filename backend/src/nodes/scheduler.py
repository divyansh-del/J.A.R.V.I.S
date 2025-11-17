from typing import Dict, Any
from datetime import datetime
from .base import BaseNode

class SchedulerNode(BaseNode):
    """
    Scheduler Trigger Node
    
    Triggers the flow on a schedule (cron-like).
    
    Configuration:
    - schedule_type: Type of schedule (interval, cron, daily, weekly)
    - interval_minutes: For interval type (run every X minutes)
    - cron_expression: For cron type
    - time: For daily/weekly type (HH:MM format)
    - day_of_week: For weekly type (0-6, Monday=0)
    """
    
    async def execute(self, input_data: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Scheduler nodes trigger the flow.
        This method just passes through the trigger time.
        """
        return {
            "success": True,
            "triggered_at": datetime.utcnow().isoformat(),
            "schedule_type": config.get("schedule_type", "manual"),
            "trigger_data": input_data
        }
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "schedule_type": {
                    "type": "string",
                    "enum": ["interval", "cron", "daily", "weekly"],
                    "default": "daily",
                    "title": "Schedule Type"
                },
                "interval_minutes": {
                    "type": "number",
                    "title": "Interval (minutes)",
                    "default": 60,
                    "description": "For interval type"
                },
                "cron_expression": {
                    "type": "string",
                    "title": "Cron Expression",
                    "description": "For cron type (e.g., '0 9 * * *')"
                },
                "time": {
                    "type": "string",
                    "title": "Time (HH:MM)",
                    "default": "09:00",
                    "description": "For daily/weekly type"
                },
                "day_of_week": {
                    "type": "number",
                    "title": "Day of Week",
                    "default": 0,
                    "description": "For weekly type (0=Monday, 6=Sunday)"
                }
            },
            "required": ["schedule_type"]
        }
