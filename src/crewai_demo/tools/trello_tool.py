"""Trello integration tool and utilities for creating cards."""
from __future__ import annotations

import os
from typing import TYPE_CHECKING, Optional, Type

import requests
from pydantic import BaseModel, Field

from crewai.tools import BaseTool

if TYPE_CHECKING:
    from crewai_demo.models import TrelloCardCreated, TrelloCardsOutput, TrelloCardsToCreateOutput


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


# ============================================================================
# Utility Functions (for programmatic card creation)
# ============================================================================

def create_trello_cards_batch(cards_to_create: "TrelloCardsToCreateOutput") -> "TrelloCardsOutput":
    """
    Create multiple Trello cards programmatically from agent output.
    
    This function is called AFTER the agent has generated the structured list
    of cards to create, ensuring all cards are created reliably.
    
    Args:
        cards_to_create: Structured output from agent with list of cards
        
    Returns:
        TrelloCardsOutput with results of card creation
    """
    # Import here to avoid circular imports
    from crewai_demo.models import TrelloCardCreated, TrelloCardsOutput
    
    api_key = os.getenv("TRELLO_API_KEY")
    token = os.getenv("TRELLO_TOKEN")
    board_id = os.getenv("TRELLO_BOARD_ID")
    
    created_cards: list[TrelloCardCreated] = []
    total_success = 0
    total_failed = 0
    
    # Check if Trello is configured
    trello_configured = all([api_key, token, board_id])
    
    print(f"\n📋 Creating {len(cards_to_create.cards)} Trello cards...")
    
    for i, card in enumerate(cards_to_create.cards, 1):
        print(f"   [{i}/{len(cards_to_create.cards)}] Creating: {card.title}")
        
        if not trello_configured:
            # Simulate success when Trello is not configured
            created_cards.append(TrelloCardCreated(
                title=card.title,
                list_name=card.list_name,
                labels=card.labels,
                url="",
                success=True,
                error_message="(Trello not configured - simulated)"
            ))
            total_success += 1
            print(f"       ⚠️  Simulated (Trello not configured)")
            continue
        
        # Get list ID
        list_id = _get_list_id_for_batch(board_id, card.list_name, api_key, token)
        if not list_id:
            created_cards.append(TrelloCardCreated(
                title=card.title,
                list_name=card.list_name,
                labels=card.labels,
                url="",
                success=False,
                error_message=f"List '{card.list_name}' not found"
            ))
            total_failed += 1
            print(f"       ❌ Failed: List not found")
            continue
        
        # Prepare card data
        url = "https://api.trello.com/1/cards"
        params = {
            "key": api_key,
            "token": token,
            "idList": list_id,
            "name": card.title,
            "desc": card.description,
        }
        
        # Add labels if specified
        if card.labels:
            label_ids = _get_label_ids_for_batch(board_id, card.labels, api_key, token)
            if label_ids:
                params["idLabels"] = ",".join(label_ids)
        
        try:
            response = requests.post(url, params=params, timeout=10)
            
            if response.status_code == 200:
                card_data = response.json()
                created_cards.append(TrelloCardCreated(
                    title=card.title,
                    list_name=card.list_name,
                    labels=card.labels,
                    url=card_data.get("shortUrl", ""),
                    success=True,
                    error_message=""
                ))
                total_success += 1
                print(f"       ✅ Created: {card_data.get('shortUrl', 'URL not available')}")
            else:
                created_cards.append(TrelloCardCreated(
                    title=card.title,
                    list_name=card.list_name,
                    labels=card.labels,
                    url="",
                    success=False,
                    error_message=f"API error: {response.status_code}"
                ))
                total_failed += 1
                print(f"       ❌ Failed: {response.status_code}")
                
        except requests.RequestException as e:
            created_cards.append(TrelloCardCreated(
                title=card.title,
                list_name=card.list_name,
                labels=card.labels,
                url="",
                success=False,
                error_message=str(e)
            ))
            total_failed += 1
            print(f"       ❌ Error: {str(e)}")
    
    # Build summary
    if trello_configured:
        summary = f"Created {total_success} cards successfully"
        if total_failed > 0:
            summary += f", {total_failed} failed"
    else:
        summary = f"Simulated creation of {total_success} cards (Trello not configured)"
    
    print(f"\n📋 Trello Summary: {summary}")
    
    return TrelloCardsOutput(
        cards_created=created_cards,
        total_created=total_success,
        total_failed=total_failed,
        summary=summary
    )


def _get_list_id_for_batch(board_id: str, list_name: str, api_key: str, token: str) -> Optional[str]:
    """Get the list ID by name from a board (utility version)."""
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


def _get_label_ids_for_batch(board_id: str, label_colors: list[str], api_key: str, token: str) -> list[str]:
    """Get label IDs by color from a board (utility version)."""
    url = f"https://api.trello.com/1/boards/{board_id}/labels"
    params = {"key": api_key, "token": token}
    label_ids = []
    
    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            labels = response.json()
            colors_lower = [c.lower() for c in label_colors]
            for label in labels:
                if label["color"] in colors_lower:
                    label_ids.append(label["id"])
    except requests.RequestException:
        pass
    return label_ids

