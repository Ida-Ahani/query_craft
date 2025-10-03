from pydantic_settings import BaseSettings


class Envs(BaseSettings):

    # PostgreSQL Configuration
    POSTGRES_DSN: str

    LLM_MODEL_NAME: str
    LLM_MODEL_TEMPRATURE: str

    OLLAMA_BASE_URL: str

    PROMPT_PATH: str

    GRAPH_PATH: str

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


envs = Envs()
