from fastapi import APIRouter, HTTPException, Depends
from src.agent.agent import Agent
from src.app.schemas import QueryRequest, QueryResponse
from src.utils.console_logger import log_info, log_error

routers = APIRouter(prefix="/api")


def get_agent() -> Agent:
    """FastAPI dependency to provide a shared Agent instance.
    Agent is a singleton, so calling Agent() will reuse the same instance.
    """
    return Agent()


@routers.post("/query/", response_model=QueryResponse)
async def process_query(
    request: QueryRequest, agent: Agent = Depends(get_agent)
) -> QueryResponse:
    """
    Process a natural language query and return SQL query results

    Args:
        request: QueryRequest containing the natural language query

    Returns:
        QueryResponse containing the generated SQL, validation status, and results

    Raises:
        HTTPException: If there's an error processing the query
    """
    log_info("Query request received", extra={"query": request.query})
    try:
        log_info("Agent run started...")
        state = await agent.run(request.query)
        log_info("Agent run finished", extra={"valid": state.get("valid", False)})

        return QueryResponse(
            generated_query=state["generated_query"],
            valid=state["valid"],
            result=state["result"],
        )
    except Exception as e:
        log_error("query processing failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@routers.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "Query Craft API is running",
        "version": "1.0.0",
        "endpoints": {
            "query": "/api/query/",
        },
    }
