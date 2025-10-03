from src.utils.singleton import singleton
from src.config.envs import envs
import os


@singleton
class Config:

    POSTGRES = {
        "DSN": envs.POSTGRES_DSN,
    }

    LLM = {
        "MODEL_NAME": envs.LLM_MODEL_NAME,
        "TEMPRATURE": envs.LLM_MODEL_TEMPRATURE,
        "BASE_URL": envs.OLLAMA_BASE_URL,
        "PROMPT_PATH": envs.PROMPT_PATH,
    }

    GRAPH_PATH = envs.GRAPH_PATH
