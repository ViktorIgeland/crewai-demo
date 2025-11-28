"""Trello integration tool for creating cards."""
import os
from typing import Optional, Type

import requests
from pydantic import BaseModel, Field

from crewai.tools import BaseTool


class TrelloCreateCardInput(BaseModel):
    """Input schema for creating a Trello card."""

    title: str = Field(..., description="The title of the card (feature name or action item)")
    description: str = Field(..., description="Detailed description of the card using Markdown formatting (headers with ##, bullet lists with -, checkboxes with - [ ], bold with **text**)")
    list_name: str = Field(
        default="To Do",
        description="Name of the list to add the card to (e.g., 'To Do', 'Backlog', 'High Priority')"
    )
    labels: Optional[str] = Field(
        default=None,
        description="Comma-separated label colors to apply (e.g., 'red,yellow' for urgent items). Available: red, orange, yellow, green, blue, purple"
    )


class TrelloCreateCardTool(BaseTool):
    """Tool for creating cards in Trello."""
    
    name: str = "trello_create_card"
    description: str = (
        "Create a new card in Trello to track a feature request, action item, or task. "
        "Use this to add items to the product backlog with proper descriptions and labels. "
        "Cards can be assigned to different lists like 'To Do', 'Backlog', or 'High Priority'."
    )
    args_schema: Type[BaseModel] = TrelloCreateCardInput

    def _get_list_id(self, board_id: str, list_name: str, api_key: str, token: str) -> Optional[str]:
        """Get the list ID by name from a board."""
        url = f"https://api.trello.com/1/boards/{board_id}/lists"
        params = {"key": api_key, "token": token}
        
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                lists = response.json()
                for lst in lists:
                    if lst["name"].lower() == list_name.lower():
                        return lst["id"]
                # If list not found, return first list
                if lists:
                    return lists[0]["id"]
        except requests.RequestException:
            pass
        return None

    def _get_label_ids(self, board_id: str, label_colors: list[str], api_key: str, token: str) -> list[str]:
        """Get label IDs by color from a board."""
        url = f"https://api.trello.com/1/boards/{board_id}/labels"
        params = {"key": api_key, "token": token}
        label_ids = []
        
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                labels = response.json()
                for label in labels:
                    if label["color"] in label_colors:
                        label_ids.append(label["id"])
        except requests.RequestException:
            pass
        return label_ids

    def _run(
        self,
        title: str,
        description: str,
        list_name: str = "To Do",
        labels: Optional[str] = None
    ) -> str:
        """Create a card in Trello."""
        api_key = os.getenv("TRELLO_API_KEY")
        token = os.getenv("TRELLO_TOKEN")
        board_id = os.getenv("TRELLO_BOARD_ID")
        
        if not all([api_key, token, board_id]):
            return (
                f"⚠️ Trello not configured. In production, this would create:\n\n"
                f"📋 **Card:** {title}\n"
                f"📝 **List:** {list_name}\n"
                f"🏷️ **Labels:** {labels or 'none'}\n"
                f"📄 **Description:**\n{description}\n\n"
                "To enable: Set TRELLO_API_KEY, TRELLO_TOKEN, and TRELLO_BOARD_ID environment variables."
            )
        
        # Get the list ID
        list_id = self._get_list_id(board_id, list_name, api_key, token)
        if not list_id:
            return f"❌ Could not find list '{list_name}' on the board"
        
        # Prepare card data
        url = "https://api.trello.com/1/cards"
        params = {
            "key": api_key,
            "token": token,
            "idList": list_id,
            "name": title,
            "desc": description,
        }
        
        # Add labels if specified
        if labels:
            label_colors = [l.strip().lower() for l in labels.split(",")]
            label_ids = self._get_label_ids(board_id, label_colors, api_key, token)
            if label_ids:
                params["idLabels"] = ",".join(label_ids)
        
        try:
            response = requests.post(url, params=params, timeout=10)
            
            if response.status_code == 200:
                card = response.json()
                return f"✅ Created Trello card: '{title}' in list '{list_name}'\n🔗 {card.get('shortUrl', 'URL not available')}"
            else:
                return f"❌ Failed to create card: {response.status_code} - {response.text}"
                
        except requests.RequestException as e:
            return f"❌ Error creating Trello card: {str(e)}"


class TrelloListCardsInput(BaseModel):
    """Input schema for listing Trello cards."""
    
    list_name: str = Field(
        default="To Do",
        description="Name of the list to get cards from"
    )


class TrelloListCardsTool(BaseTool):
    """Tool for listing cards in a Trello list."""
    
    name: str = "trello_list_cards"
    description: str = "List all cards in a specific Trello list to see existing items."
    args_schema: Type[BaseModel] = TrelloListCardsInput

    def _run(self, list_name: str = "To Do") -> str:
        """List cards in a Trello list."""
        api_key = os.getenv("TRELLO_API_KEY")
        token = os.getenv("TRELLO_TOKEN")
        board_id = os.getenv("TRELLO_BOARD_ID")
        
        if not all([api_key, token, board_id]):
            return "⚠️ Trello not configured. Set TRELLO_API_KEY, TRELLO_TOKEN, and TRELLO_BOARD_ID."
        
        # Get lists
        url = f"https://api.trello.com/1/boards/{board_id}/lists"
        params = {"key": api_key, "token": token, "cards": "open"}
        
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                lists = response.json()
                for lst in lists:
                    if lst["name"].lower() == list_name.lower():
                        cards = lst.get("cards", [])
                        if not cards:
                            return f"No cards in '{list_name}'"
                        card_list = "\n".join([f"- {card['name']}" for card in cards])
                        return f"Cards in '{list_name}':\n{card_list}"
                return f"List '{list_name}' not found"
            else:
                return f"❌ Failed to list cards: {response.status_code}"
        except requests.RequestException as e:
            return f"❌ Error: {str(e)}"

