# src/graph/state.py
from typing import List, TypedDict

class ConversationState(TypedDict):
    messages: List[str]
    pilot_language: str
    atc_language: str