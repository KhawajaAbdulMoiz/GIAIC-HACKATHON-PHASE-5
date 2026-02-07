import aiohttp
import json
from typing import Dict, Any, Optional, List
from datetime import datetime
import uuid


class DaprStateClient:
    """
    Client for interacting with Dapr state store component
    """
    
    def __init__(self, dapr_http_port: int = 3500):
        self.dapr_http_port = dapr_http_port
        self.base_url = f"http://localhost:{dapr_http_port}"
        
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
                        print(f"Response: {await response.text()}")
                        return None
        except Exception as e:
            print(f"Error getting state: {str(e)}")
            return None
            
    async def save_state(self, store_name: str, key: str, value: Any, etag: Optional[str] = None) -> bool:
        """
        Save state to a Dapr state store
        """
        url = f"{self.base_url}/v1.0/state/{store_name}"
        
        state_item = {
            "key": key,
            "value": value
        }
        
        if etag:
            state_item["etag"] = etag
            
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=[state_item]) as response:
                    if response.status == 200 or response.status == 204:
                        return True
                    else:
                        print(f"Failed to save state: {response.status}")
                        print(f"Response: {await response.text()}")
                        return False
        except Exception as e:
            print(f"Error saving state: {str(e)}")
            return False
            
    async def save_multiple_states(self, store_name: str, states: List[Dict[str, Any]], etag: Optional[str] = None) -> bool:
        """
        Save multiple state values to a Dapr state store
        """
        url = f"{self.base_url}/v1.0/state/{store_name}"
        
        # Format the state items
        state_items = []
        for state in states:
            item = {
                "key": state["key"],
                "value": state["value"]
            }
            if etag:
                item["etag"] = etag
            if "options" in state:
                item["options"] = state["options"]
                
            state_items.append(item)
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=state_items) as response:
                    if response.status == 200 or response.status == 204:
                        return True
                    else:
                        print(f"Failed to save multiple states: {response.status}")
                        print(f"Response: {await response.text()}")
                        return False
        except Exception as e:
            print(f"Error saving multiple states: {str(e)}")
            return False
            
    async def delete_state(self, store_name: str, key: str, etag: Optional[str] = None) -> bool:
        """
        Delete a state value from a Dapr state store
        """
        url = f"{self.base_url}/v1.0/state/{store_name}/{key}"
        
        if etag:
            url += f"?etag={etag}"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.delete(url) as response:
                    if response.status == 200 or response.status == 204:
                        return True
                    else:
                        print(f"Failed to delete state: {response.status}")
                        print(f"Response: {await response.text()}")
                        return False
        except Exception as e:
            print(f"Error deleting state: {str(e)}")
            return False
            
    async def get_bulk_state(self, store_name: str, keys: List[str], parallelism: int = 1) -> Optional[Dict[str, Any]]:
        """
        Get multiple state values from a Dapr state store
        """
        # Join keys with commas
        keys_param = ','.join(keys)
        url = f"{self.base_url}/v1.0/state/{store_name}/bulk?keys={keys_param}&parallelism={parallelism}"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        print(f"Failed to get bulk state: {response.status}")
                        print(f"Response: {await response.text()}")
                        return None
        except Exception as e:
            print(f"Error getting bulk state: {str(e)}")
            return None


# Global Dapr state client instance
dapr_state_client = DaprStateClient()


# Utility functions for specific use cases
async def get_conversation_state(conversation_id: str) -> Optional[Dict[str, Any]]:
    """
    Get conversation state from Dapr state store
    """
    return await dapr_state_client.get_state("statestore", f"conversation-{conversation_id}")


async def save_conversation_state(conversation_id: str, state: Dict[str, Any]) -> bool:
    """
    Save conversation state to Dapr state store
    """
    return await dapr_state_client.save_state("statestore", f"conversation-{conversation_id}", state)


async def get_user_preferences(user_id: str) -> Optional[Dict[str, Any]]:
    """
    Get user preferences from Dapr state store
    """
    return await dapr_state_client.get_state("statestore", f"user-preferences-{user_id}")


async def save_user_preferences(user_id: str, preferences: Dict[str, Any]) -> bool:
    """
    Save user preferences to Dapr state store
    """
    return await dapr_state_client.save_state("statestore", f"user-preferences-{user_id}", preferences)


async def get_task_state(task_id: str) -> Optional[Dict[str, Any]]:
    """
    Get task state from Dapr state store
    """
    return await dapr_state_client.get_state("statestore", f"task-{task_id}")


async def save_task_state(task_id: str, state: Dict[str, Any]) -> bool:
    """
    Save task state to Dapr state store
    """
    return await dapr_state_client.save_state("statestore", f"task-{task_id}", state)