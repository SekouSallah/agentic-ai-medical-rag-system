"""LLM configuration and initialization."""

import os
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.callbacks import get_openai_callback
from dotenv import load_dotenv

load_dotenv()


class LLMConfig:
    """Configuration for LLM models."""
    
    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.model_name = os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')
        self.temperature = float(os.getenv('TEMPERATURE', 0.7))
        self.max_tokens = int(os.getenv('MAX_TOKENS', 2048))
        self.top_p = float(os.getenv('TOP_P', 0.9))
    
    def get_model(self):
        """Get configured LLM model."""
        return ChatOpenAI(
            api_key=self.api_key,
            model=self.model_name,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            top_p=self.top_p
        )


# Initialize LLM config
llm_config = LLMConfig()
