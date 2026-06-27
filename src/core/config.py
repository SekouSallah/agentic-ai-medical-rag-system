"""LLM configuration and initialization."""

import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass


class DummyLLM:
    """Simple local fallback LLM used when no external LLM key is provided."""
    def __init__(self, temperature: float = 0.7, max_tokens: int = 2048):
        self.temperature = temperature
        self.max_tokens = max_tokens

    class _Resp:
        def __init__(self, content: str):
            self.content = content

    def invoke(self, messages):
        if not messages:
            return DummyLLM._Resp("No input provided")
        text = messages[-1].content if hasattr(messages[-1], 'content') else str(messages[-1])
        if "what is" in text.lower() or text.strip().endswith('?'):
            answer = f"Summary: {text.strip()}. (Simulated response — configure GROQ for production.)"
        elif "analyze" in text.lower() or "diagnos" in text.lower():
            answer = "Possible causes include infections matching the symptoms; clinical evaluation recommended."
        else:
            answer = "Information based on local knowledge base. (Simulated response)"
        return DummyLLM._Resp(answer)


class GroqLLM:
    """Groq API client using langchain-groq (ChatGroq)."""
    def __init__(self, api_key: str, model: str = 'grok-1', temperature: float = 0.7, max_tokens: int = 1024):
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._llm = None
        try:
            from langchain_groq import ChatGroq
            self._llm = ChatGroq(
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                api_key=api_key
            )
        except Exception:
            pass

    def invoke(self, messages):
        if self._llm is None:
            return DummyLLM._Resp("LangChain Groq not available — install langchain-groq")
        try:
            return self._llm.invoke(messages)
        except Exception as e:
            return DummyLLM._Resp(f"Groq API error: {e}")


class LLMConfig:
    """Configuration for LLM models using Groq with a local fallback."""

    def __init__(self):
        self.groq_key = os.getenv('GROQ_API_KEY')
        self.groq_model = os.getenv('GROQ_MODEL', 'grok-1')
        self.temperature = float(os.getenv('TEMPERATURE', 0.7))
        self.max_tokens = int(os.getenv('MAX_TOKENS', 2048))

    def get_model(self):
        if self.groq_key:
            try:
                return GroqLLM(api_key=self.groq_key, model=self.groq_model, temperature=self.temperature, max_tokens=self.max_tokens)
            except Exception:
                pass
        return DummyLLM(temperature=self.temperature, max_tokens=self.max_tokens)


llm_config = LLMConfig()
