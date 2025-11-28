"""Slack integration tool for posting notifications."""
import os
from typing import Type

import requests
from pydantic import BaseModel, Field

from crewai.tools import BaseTool


class SlackNotifyInput(BaseModel):
    """Input schema for Slack notification."""

    message: str = Field(..., description="The message to post to Slack. Supports markdown formatting.")
    

class SlackNotifyTool(BaseTool):
    """Tool for posting messages to Slack via webhook."""
    
    name: str = "slack_notify"
    description: str = (
        "Post a notification message to Slack to inform the team about important updates. "
        "Use this to share summaries, alerts, or completed analysis results. "
        "The message supports Slack markdown formatting. "
        "IMPORTANT: Only call this tool ONCE. After calling, your task is complete."
    )
    args_schema: Type[BaseModel] = SlackNotifyInput
    result_as_answer: bool = True

    def _run(self, message: str) -> str:
        """Post a message to Slack via webhook."""
        webhook_url = os.getenv("SLACK_WEBHOOK_URL")
        
        # Normalize escaped newlines (agent sometimes passes literal \n)
        message = message.replace("\\n", "\n")
        
        if not webhook_url:
            return (
                "⚠️ SLACK_WEBHOOK_URL not configured. "
                "In production, this would post to Slack:\n\n"
                f"{message}\n\n"
                "To enable: Set SLACK_WEBHOOK_URL environment variable."
            )
        
        payload = {
            "text": message,
            "unfurl_links": False,
            "unfurl_media": False,
        }
        
        try:
            response = requests.post(webhook_url, json=payload, timeout=10)
            
            if response.status_code == 200:
                return f"✅ Successfully posted to Slack"
            else:
                return f"❌ Failed to post to Slack: {response.status_code} - {response.text}"
                
        except requests.RequestException as e:
            return f"❌ Error posting to Slack: {str(e)}"

