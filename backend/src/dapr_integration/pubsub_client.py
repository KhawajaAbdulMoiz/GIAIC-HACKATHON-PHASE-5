import aiohttp
import json
from typing import Dict, Any, Optional
from datetime import datetime
import os


class DaprPubSubClient:
    """
    Client for interacting with Dapr pub/sub component
    """
    
    def __init__(self, dapr_http_port: int = 3500):
        self.dapr_http_port = dapr_http_port
        self.base_url = f"http://localhost:{dapr_http_port}"
        
    async def publish_event(self, pubsub_name: str, topic_name: str, data: Dict[str, Any]) -> bool:
        """
        Publish an event to a Dapr pub/sub component
        """
        url = f"{self.base_url}/v1.0/publish/{pubsub_name}/{topic_name}"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data) as response:
                    if response.status == 200 or response.status == 204:
                        return True
                    else:
                        print(f"Failed to publish event: {response.status}")
                        print(f"Response: {await response.text()}")
                        return False
        except Exception as e:
            print(f"Error publishing event: {str(e)}")
            return False

    async def subscribe_to_topic(self, pubsub_name: str, topic_name: str, callback_func) -> bool:
        """
        Subscribe to a Dapr pub/sub topic
        Note: This is a simplified representation. Actual subscription would be handled differently in a real implementation.
        """
        # In a real implementation, this would set up a subscription to the Dapr pub/sub component
        # For now, we'll just document the intended behavior
        print(f"Subscribed to topic: {topic_name} in pubsub: {pubsub_name}")
        return True

    async def get_subscriptions(self, pubsub_name: str) -> Optional[list]:
        """
        Get list of subscriptions for a pubsub component
        """
        url = f"{self.base_url}/v1.0/subscriptions/{pubsub_name}"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        print(f"Failed to get subscriptions: {response.status}")
                        return None
        except Exception as e:
            print(f"Error getting subscriptions: {str(e)}")
            return None


# Global Dapr pubsub client instance
dapr_pubsub_client = DaprPubSubClient()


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
    
    return await dapr_pubsub_client.publish_event("pubsub", "task-events", event_data)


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
    
    return await dapr_pubsub_client.publish_event("pubsub", "reminders", event_data)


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
    
    return await dapr_pubsub_client.publish_event("pubsub", "task-updates", event_data)