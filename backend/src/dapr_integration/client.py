import aiohttp
import json
from typing import Dict, Any, Optional
import os
from pydantic import BaseModel
from datetime import datetime


class DaprClient:
    """
    Client for interacting with Dapr sidecar
    """
    
    def __init__(self, dapr_http_port: int = 3500, dapr_grpc_port: int = 50001):
        self.dapr_http_port = dapr_http_port
        self.dapr_grpc_port = dapr_grpc_port
        self.base_url = f"http://localhost:{dapr_http_port}"
        
    async def publish_event(self, pubsub_name: str, topic_name: str, data: Dict[str, Any]) -> bool:
        """
        Publish an event to a Dapr pub/sub component
        """
        url = f"{self.base_url}/v1.0/publish/{pubsub_name}/{topic_name}"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data) as response:
                    if response.status == 200:
                        return True
                    else:
                        print(f"Failed to publish event: {response.status}")
                        return False
        except Exception as e:
            print(f"Error publishing event: {str(e)}")
            return False
            
    async def get_state(self, store_name: str, key: str) -> Optional[Any]:
        """
        Get state from a Dapr state store
        """
        url = f"{self.base_url}/v1.0/state/{store_name}/{key}"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.json()
                    elif response.status == 404:
                        # Key not found
                        return None
                    else:
                        print(f"Failed to get state: {response.status}")
                        return None
        except Exception as e:
            print(f"Error getting state: {str(e)}")
            return None
            
    async def save_state(self, store_name: str, key: str, value: Any) -> bool:
        """
        Save state to a Dapr state store
        """
        url = f"{self.base_url}/v1.0/state/{store_name}"
        state_item = {
            "key": key,
            "value": value
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=[state_item]) as response:
                    if response.status == 200:
                        return True
                    else:
                        print(f"Failed to save state: {response.status}")
                        return False
        except Exception as e:
            print(f"Error saving state: {str(e)}")
            return False
            
    async def get_secret(self, store_name: str, key: str, metadata: Optional[Dict[str, str]] = None) -> Optional[str]:
        """
        Get a secret from a Dapr secret store
        """
        url = f"{self.base_url}/v1.0/secrets/{store_name}/{key}"
        if metadata:
            # Convert metadata to query params
            params = "&".join([f"metadata.{k}={v}" for k, v in metadata.items()])
            url += f"?{params}"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        secret_data = await response.json()
                        # Return the secret value (Dapr returns a dict with key as the secret name)
                        return list(secret_data.values())[0] if secret_data else None
                    else:
                        print(f"Failed to get secret: {response.status}")
                        return None
        except Exception as e:
            print(f"Error getting secret: {str(e)}")
            return None


# Global Dapr client instance
dapr_client = DaprClient()


# Utility functions for specific use cases
async def publish_task_event(event_type: str, task_id: str, user_id: str, payload: Dict[str, Any]):
    """
    Publish a task-related event
    """
    event_data = {
        "event_type": event_type,
        "task_id": task_id,
        "user_id": user_id,
        "timestamp": datetime.utcnow().isoformat(),
        "payload": payload
    }
    
    return await dapr_client.publish_event("pubsub", "task-events", event_data)


async def publish_reminder_event(task_id: str, user_id: str, reminder_time: str, task_details: Dict[str, Any]):
    """
    Publish a reminder event
    """
    event_data = {
        "task_id": task_id,
        "user_id": user_id,
        "reminder_time": reminder_time,
        "task_details": task_details,
        "timestamp": datetime.utcnow().isoformat()
    }
    
    return await dapr_client.publish_event("pubsub", "reminders", event_data)


async def publish_sync_event(task_id: str, user_id: str, operation: str, updated_fields: Dict[str, Any]):
    """
    Publish a real-time sync event
    """
    event_data = {
        "task_id": task_id,
        "user_id": user_id,
        "operation": operation,
        "updated_fields": updated_fields,
        "timestamp": datetime.utcnow().isoformat()
    }
    
    return await dapr_client.publish_event("pubsub", "task-updates", event_data)