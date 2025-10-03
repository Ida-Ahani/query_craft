from pathlib import Path
from langchain_core.prompts import ChatPromptTemplate


def get_prompt(prompt_path: str) -> ChatPromptTemplate:
    template_text = Path(prompt_path).read_text()
    return ChatPromptTemplate.from_template(template_text)
