import aiohttp
import json
from typing import Dict, Any, Optional
from datetime import datetime
import uuid


class DaprJobsClient:
    """
    Client for interacting with Dapr Jobs API for exact-time scheduling
    """
    
    def __init__(self, dapr_http_port: int = 3500):
        self.dapr_http_port = dapr_http_port
        self.base_url = f"http://localhost:{dapr_http_port}"
        
    async def schedule_job(self, job_name: str, schedule: str, topic: str, 
                          pubsub_name: str, data: Dict[str, Any], 
                          metadata: Optional[Dict[str, str]] = None) -> bool:
        """
        Schedule a job using Dapr Jobs API
        """
        url = f"{self.base_url}/v1.0/jobs"
        
        job_data = {
            "name": job_name,
            "schedule": schedule,  # Cron expression
            "target": {
                "type": "pubsub",
                "uri": f"{pubsub_name}.{topic}"
            },
            "data": data
        }
        
        if metadata:
            job_data["metadata"] = metadata
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=job_data) as response:
                    if response.status in [200, 201, 204]:
                        return True
                    else:
                        print(f"Failed to schedule job: {response.status}")
                        print(f"Response: {await response.text()}")
                        return False
        except Exception as e:
            print(f"Error scheduling job: {str(e)}")
            return False

    async def schedule_reminder_job(self, task_id: str, user_id: str, reminder_time: datetime, task_details: Dict[str, Any]) -> bool:
        """
        Schedule a reminder job using Dapr Jobs API
        """
        # Convert the reminder time to a cron expression
        # This is a simplified conversion - in reality, you'd need more sophisticated parsing
        cron_expr = f"{reminder_time.minute} {reminder_time.hour} {reminder_time.day} {reminder_time.month} ? {reminder_time.year}"
        
        job_data = {
            "task_id": task_id,
            "user_id": user_id,
            "task_details": task_details,
            "execution_time": reminder_time.isoformat()
        }
        
        # Create a unique job name for this reminder
        job_name = f"reminder-{task_id}-{int(reminder_time.timestamp())}"
        
        return await self.schedule_job(
            job_name=job_name,
            schedule=cron_expr,
            topic="reminders",
            pubsub_name="pubsub",
            data=job_data
        )

    async def schedule_recurring_task_job(self, task_id: str, recurrence_rule: Dict[str, Any]) -> bool:
        """
        Schedule a recurring task job using Dapr Jobs API
        """
        # Create a cron expression based on the recurrence rule
        frequency = recurrence_rule.get("frequency", "daily")
        interval = recurrence_rule.get("interval", 1)
        
        # Create appropriate cron expression based on frequency
        if frequency == "daily":
            # Every day at a specific time (using 9 AM as example)
            cron_expr = f"0 9 */{interval} * *"
        elif frequency == "weekly":
            # Every week at a specific day and time (using Monday at 9 AM as example)
            day_of_week = recurrence_rule.get("days_of_week", ["monday"])[0] if recurrence_rule.get("days_of_week") else "monday"
            day_map = {"monday": 1, "tuesday": 2, "wednesday": 3, "thursday": 4, "friday": 5, "saturday": 6, "sunday": 0}
            day_num = day_map.get(day_of_week, 1)
            cron_expr = f"0 9 * * {day_num}"
        elif frequency == "monthly":
            # Every month on a specific day at a specific time (using day 1 at 9 AM as example)
            day_of_month = recurrence_rule.get("day_of_month", 1)
            cron_expr = f"0 9 {day_of_month} */{interval} *"
        elif frequency == "yearly":
            # Every year on a specific month, day, and time (using Jan 1 at 9 AM as example)
            cron_expr = f"0 9 1 1 *"
        else:
            # Default to daily
            cron_expr = f"0 9 */1 * *"
        
        job_data = {
            "task_id": task_id,
            "recurrence_rule": recurrence_rule,
            "action": "process_recurring_task"
        }
        
        # Create a unique job name for this recurring task
        job_name = f"recurring-task-{task_id}"
        
        return await self.schedule_job(
            job_name=job_name,
            schedule=cron_expr,
            topic="task-events",
            pubsub_name="pubsub",
            data=job_data
        )

    async def cancel_job(self, job_name: str) -> bool:
        """
        Cancel a scheduled job
        """
        url = f"{self.base_url}/v1.0/jobs/{job_name}"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.delete(url) as response:
                    if response.status in [200, 204]:
                        return True
                    else:
                        print(f"Failed to cancel job: {response.status}")
                        print(f"Response: {await response.text()}")
                        return False
        except Exception as e:
            print(f"Error cancelling job: {str(e)}")
            return False

    async def get_job_status(self, job_name: str) -> Optional[Dict[str, Any]]:
        """
        Get the status of a scheduled job
        """
        url = f"{self.base_url}/v1.0/jobs/{job_name}"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        print(f"Failed to get job status: {response.status}")
                        print(f"Response: {await response.text()}")
                        return None
        except Exception as e:
            print(f"Error getting job status: {str(e)}")
            return None

    async def list_jobs(self) -> Optional[list]:
        """
        List all scheduled jobs
        """
        url = f"{self.base_url}/v1.0/jobs"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        print(f"Failed to list jobs: {response.status}")
                        print(f"Response: {await response.text()}")
                        return None
        except Exception as e:
            print(f"Error listing jobs: {str(e)}")
            return None


# Global Dapr Jobs client instance
dapr_jobs_client = DaprJobsClient()


# Utility functions for specific use cases
async def schedule_reminder_job(task_id: str, user_id: str, reminder_time: datetime, task_details: Dict[str, Any]) -> bool:
    """
    Schedule a reminder job using Dapr Jobs API
    """
    return await dapr_jobs_client.schedule_reminder_job(task_id, user_id, reminder_time, task_details)


async def schedule_recurring_task_job(task_id: str, recurrence_rule: Dict[str, Any]) -> bool:
    """
    Schedule a recurring task job using Dapr Jobs API
    """
    return await dapr_jobs_client.schedule_recurring_task_job(task_id, recurrence_rule)


async def cancel_job(job_name: str) -> bool:
    """
    Cancel a scheduled job
    """
    return await dapr_jobs_client.cancel_job(job_name)