from typing import TypedDict, Dict, Any, List

class TelecomAssistantState(TypedDict):
    """State definition for the telecom assistant workflow"""
    query: str
    customer_info: Dict[str, Any]
    classification: str
    intermediate_responses: Dict[str, Any]
    final_response: str
    chat_history: List[Dict[str, str]]
