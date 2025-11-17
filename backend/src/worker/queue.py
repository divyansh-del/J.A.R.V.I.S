"""
Task queue implementation with Redis fallback to in-memory queue.
"""
import asyncio
from typing import Dict, Any, Optional
from queue import Queue
import threading
from ..config import settings

# In-memory queue fallback
in_memory_queue = Queue()
workers_running = False

class TaskQueue:
    """Simple task queue with Redis or in-memory fallback."""
    
    def __init__(self):
        self.use_redis = settings.use_redis
        self.redis_client = None
        
        if self.use_redis:
            try:
                import redis
                self.redis_client = redis.from_url(settings.REDIS_URL)
                self.redis_client.ping()
                print("[QUEUE] Using Redis for task queue")
            except Exception as e:
                print(f"[QUEUE] Redis connection failed: {e}")
                print("[QUEUE] Falling back to in-memory queue")
                self.use_redis = False
    
    async def enqueue(self, task_name: str, task_data: Dict[str, Any]) -> str:
        """Enqueue a task."""
        import json
        import uuid
        
        task_id = str(uuid.uuid4())
        task = {
            "id": task_id,
            "name": task_name,
            "data": task_data
        }
        
        if self.use_redis and self.redis_client:
            # Use Redis
            self.redis_client.lpush("task_queue", json.dumps(task))
        else:
            # Use in-memory queue
            in_memory_queue.put(task)
            
            # Start worker if not running
            global workers_running
            if not workers_running:
                workers_running = True
                threading.Thread(target=self._start_worker, daemon=True).start()
        
        return task_id
    
    def _start_worker(self):
        """Start in-memory worker."""
        print("[WORKER] Starting in-memory worker")
        
        while True:
            try:
                task = in_memory_queue.get(timeout=1)
                if task:
                    # Process task
                    asyncio.run(self._process_task(task))
                    in_memory_queue.task_done()
            except:
                pass
    
    async def _process_task(self, task: Dict[str, Any]):
        """Process a task."""
        task_name = task.get("name")
        task_data = task.get("data")
        
        if task_name == "execute_flow":
            await execute_flow_task(task_data)

# Global task queue instance
task_queue = TaskQueue()

async def execute_flow_task(task_data: Dict[str, Any]):
    """
    Execute a flow task.
    
    Args:
        task_data: {
            "flow_id": int,
            "flow_data": dict,
            "trigger_data": dict,
            "run_id": int,
            "db_session": optional
        }
    """
    from ..worker.executor import FlowExecutor
    from ..database import SessionLocal
    from ..models import Run
    from datetime import datetime
    
    flow_id = task_data.get("flow_id")
    flow_data = task_data.get("flow_data")
    trigger_data = task_data.get("trigger_data", {})
    run_id = task_data.get("run_id")
    
    print(f"[WORKER] Executing flow {flow_id}, run {run_id}")
    
    # Execute flow
    executor = FlowExecutor()
    try:
        result = await executor.execute_flow(flow_data, trigger_data)
        
        # Update run in database
        db = SessionLocal()
        try:
            run = db.query(Run).filter(Run.id == run_id).first()
            if run:
                run.status = "success" if result["success"] else "failed"
                run.execution_log = result["execution_log"]
                run.error_message = result.get("error")
                run.completed_at = datetime.utcnow()
                db.commit()
                print(f"[WORKER] Flow {flow_id} completed with status: {run.status}")
        finally:
            db.close()
            
    except Exception as e:
        print(f"[WORKER] Flow {flow_id} failed: {str(e)}")
        
        # Update run as failed
        db = SessionLocal()
        try:
            run = db.query(Run).filter(Run.id == run_id).first()
            if run:
                run.status = "failed"
                run.error_message = str(e)
                run.completed_at = datetime.utcnow()
                db.commit()
        finally:
            db.close()
