# Query Craft

A FastAPI-based SQL agent that turns natural language into validated SQL against a PostgreSQL database, executes it safely, and returns formatted results. The agent is built with LangGraph and LangChain (Ollama) and includes automatic database seeding for a demo e‑commerce schema.

## Getting Started

### Run with Docker Compose (recommended)
This project ships with a ready-to-run stack via Docker Compose. It brings up:
- Backend API (`FastAPI`) on port 8080
- Frontend (static demo) on port 3000
- PostgreSQL on port 5432 (volume `pgdata`)
- pgAdmin on port 5054
- Ollama on host port 11435 (forwards to container 11434)

Steps:

```bash
cd /home/ayda/projects/query_craft
# Create your .env for the backend (required). At minimum set:
# POSTGRES_DSN=postgresql+asyncpg://myuser:mypassword@postgres:5432/mydatabase
# LLM_MODEL_NAME=sqlcoder:7b-q4_K_M
# LLM_MODEL_TEMPRATURE=0.1
# OLLAMA_BASE_URL=http://ollama:11434
# PROMPT_PATH=/app/assets/llm_prompt.txt
# GRAPH_PATH=/app/assets/graph_visualization.png
# PORT=8080
# WORKER_COUNT=1

docker compose up -d --build

# Pull the LLM you want the agent to use inside the Ollama container
# (you can change the model tag as needed)
./init-ollama.sh
```

- Backend API: http://localhost:8080 (docs at `/doc`)
- Frontend: http://localhost:3000
- pgAdmin: http://localhost:5054 (default admin/admin)
- Ollama API: http://localhost:11435 → forwards to container on 11434

If you change the model in `.env` (`LLM_MODEL_NAME`), make sure you also pull it via `./init-ollama.sh` or an equivalent `docker exec ... ollama pull <model>`.

## Routes

- `GET /api/`
  - Health/info endpoint. Returns basic service info and discoverable endpoints.

- `POST /api/query/`
  - Request body:
    ```json
    { "query": "total sales by category in 2024" }
    ```
  - Response body:
    ```json
    {
      "generated_query": "SELECT ...",
      "valid": true,
      "result": "Query executed successfully\n{...}\n{...}"
    }
    ```

### Quick curl examples
```bash
# Health
curl -s http://localhost:8080/api/

# Query (example)
curl -s -X POST http://localhost:8080/api/query/ \
  -H "Content-Type: application/json" \
  -d '{"query": "give the list of the top 5 expensive products"}'
```

## Agent Architecture

<img src="assets/graph_visualization.png" alt="Agent Graph" width="560" />

The agent is implemented with LangGraph as a small state machine in `src/agent/agent.py`:

- Generate Query (`generate_query`): Uses `ChatOllama` with a structured prompt to turn the user question into SQL. The SQL is preprocessed to strip code fences.
- Validate Query (`validate_query`): Multi-step validation:
  - Blocks unsafe write/DDL keywords (INSERT/UPDATE/DELETE/DROP/ALTER/TRUNCATE)
  - Parses SQL syntax with `sqlparse`
  - Runs `EXPLAIN <sql>` via SQLAlchemy against Postgres
- Route on Valid: Conditional edge routes to execution or error.
- Execute Query (`execute_query`): Executes the SQL, formats row results to JSON-ish lines where possible, or returns a success message when there is no result set.
- Error Message (`error_message`): Returns a clear error including the generated SQL when invalid.

### Saving a Graph Image
The agent can export a PNG of the compiled graph using Pyppeteer-backed Mermaid rendering:

```python
from src.agent.agent import Agent
Agent().save_graph_visualization()
```

Configure the target path with `GRAPH_PATH` in `.env`. Ensure `pyppeteer` is installed (already in `requirements.txt`). First-time run may download Chromium.

## Data Model and Seeding
Tables are defined in `src/postgres/models.py`:
- `customers(id, name, email, registration_date)`
- `products(id, name, category, price)`
- `orders(id, customer_id, product_id, order_date, quantity, status)`

On app startup, `SeedDB.setup()` creates tables and seeds:
- 1,000 customers
- 2,000 products
- 2,000 orders

You can re-run seeding by dropping tables or using a fresh database.

## Further Improvements
- **Critic/Verifier Agent:** Add a second LLM step that reviews generated SQL for correctness and intent alignment before execution.
- **Caching for Repeated Queries:** Cache results of frequent or identical queries (e.g., Redis) to avoid repeated LLM calls and database hits.
- **Query Recall Engine:** Persist all past user questions with their generated/validated SQL. For new questions, perform semantic similarity search to find the closest past question and refine its SQL instead of generating from scratch.
- **Alembic Migrations:** Replace Base.metadata.create_all() with proper versioned schema migrations.
- **Proper Authentication and Authorization**: Require every request to include a valid API token or login credentials. This ensures the system can verify the user’s identity before executing any query, preventing unauthorized access. Also, Check each user’s permissions to determine what tables, columns, or operations they are allowed to access. This prevents users from querying sensitive data or performing unsafe actions, even if the SQL is otherwise valid.
- **Redesign for Large Databases:** When dealing with a database containing many tables, the agent should evolve from a simple “generate SQL for the whole schema” approach to a multi-step, schema-aware pipeline. First, it dynamically inspects the database to fetch tables and columns at runtime. Next, it identifies which tables are relevant to the user’s query and filters them based on the user’s access permissions, ensuring that only authorized tables and columns are considered. The agent then generates SQL using this restricted, context-aware set of tables, and finally validates the query before execution. This approach improves accuracy, efficiency, and security in complex database environments.
- **Observability & Logging:** Currently, the system only uses simple console logging, which makes it difficult to monitor, debug, or trace queries in production. A more robust observability setup would include structured logging with correlation IDs for each request, allowing queries to be traced end-to-end from user input to SQL execution. Integrating a tracing system like OpenTelemetry can provide detailed visibility into each step of the agent pipeline, including LLM calls, query validation, and database execution.

## Troubleshooting
- If the API cannot reach Postgres, verify `POSTGRES_DSN` and that the DB is reachable.
- If the model call fails, ensure Ollama is running and the model is pulled.
- If graph export fails, ensure `GRAPH_PATH` directory exists and Pyppeteer can launch Chromium.
