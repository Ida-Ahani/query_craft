from typing import TypedDict


class AgentState(TypedDict):
    user_query: str
    generated_query: str
    valid: bool
    result: str
