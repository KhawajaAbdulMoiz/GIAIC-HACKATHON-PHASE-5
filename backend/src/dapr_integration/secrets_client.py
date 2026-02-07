import aiohttp
import json
from typing import Dict, Any, Optional
from datetime import datetime


class DaprSecretsClient:
    """
    Client for interacting with Dapr secrets management component
    """
    
    def __init__(self, dapr_http_port: int = 3500):
        self.dapr_http_port = dapr_http_port
        self.base_url = f"http://localhost:{dapr_http_port}"
        
    async def get_secret(self, store_name: str, key: str, metadata: Optional[Dict[str, str]] = None) -> Optional[str]:
        """
        Get a secret from a Dapr secret store
        """
        url = f"{self.base_url}/v1.0/secrets/{store_name}/{key}"
        
        if metadata:
            # Convert metadata to query parameters
            params = "&".join([f"metadata.{k}={v}" for k, v in metadata.items()])
            url += f"?{params}"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        secret_data = await response.json()
                        # Return the secret value (Dapr returns a dict with key as the secret name)
                        return secret_data.get(key)
                    else:
                        print(f"Failed to get secret: {response.status}")
                        print(f"Response: {await response.text()}")
                        return None
        except Exception as e:
            print(f"Error getting secret: {str(e)}")
            return None

    async def get_bulk_secrets(self, store_name: str, metadata: Optional[Dict[str, str]] = None) -> Optional[Dict[str, str]]:
        """
        Get all secrets from a Dapr secret store
        """
        url = f"{self.base_url}/v1.0/secrets/{store_name}/bulk"
        
        if metadata:
            # Convert metadata to query parameters
            params = "&".join([f"metadata.{k}={v}" for k, v in metadata.items()])
            url += f"?{params}"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        print(f"Failed to get bulk secrets: {response.status}")
                        print(f"Response: {await response.text()}")
                        return None
        except Exception as e:
            print(f"Error getting bulk secrets: {str(e)}")
            return None


# Global Dapr secrets client instance
dapr_secrets_client = DaprSecretsClient()


# Utility functions for specific use cases
async def get_database_connection_string() -> Optional[str]:
    """
    Get database connection string from Dapr secrets store
    """
    return await dapr_secrets_client.get_secret("secretstore", "database-connection-string")


async def get_jwt_secret() -> Optional[str]:
    """
    Get JWT secret from Dapr secrets store
    """
    return await dapr_secrets_client.get_secret("secretstore", "jwt-secret")


async def get_kafka_brokers() -> Optional[str]:
    """
    Get Kafka brokers from Dapr secrets store
    """
    return await dapr_secrets_client.get_secret("secretstore", "kafka-brokers")


async def get_openai_api_key() -> Optional[str]:
    """
    Get OpenAI API key from Dapr secrets store
    """
    return await dapr_secrets_client.get_secret("secretstore", "openai-api-key")


async def get_dapr_component_secrets() -> Optional[Dict[str, str]]:
    """
    Get all Dapr component secrets
    """
    return await dapr_secrets_client.get_bulk_secrets("secretstore", {"component": "dapr"})