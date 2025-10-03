from pydantic import BaseModel


# Pydantic models for request/response
class QueryRequest(BaseModel):
    query: str


class QueryResponse(BaseModel):
    generated_query: str
    valid: bool
    result: str
