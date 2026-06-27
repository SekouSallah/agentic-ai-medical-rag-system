"""State management for medical RAG agent."""

from typing import Annotated, Sequence, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from pydantic import BaseModel
from langchain_core.messages import BaseMessage


@dataclass
class AgentState:
    """State for medical RAG agent."""
    
    # User input and messages
    query: str
    messages: Annotated[Sequence[BaseMessage], "Conversation history"]
    
    # Retrieved documents
    retrieved_docs: List[dict] = field(default_factory=list)
    retrieved_sources: List[str] = field(default_factory=list)
    
    # Medical context
    symptoms: List[str] = field(default_factory=list)
    diseases_identified: List[str] = field(default_factory=list)
    medications_found: List[str] = field(default_factory=list)
    
    # Agent reasoning
    reasoning: str = ""
    tools_used: List[str] = field(default_factory=list)
    
    # Final response
    response: str = ""
    confidence: float = 0.0
    
    # Metadata
    timestamp: datetime = field(default_factory=datetime.utcnow)
    processing_time: float = 0.0


class RetrievalResult(BaseModel):
    """Result from document retrieval."""
    documents: List[str]
    metadata: List[dict]
    scores: List[float]
    query: str


class ToolResponse(BaseModel):
    """Response from tool execution."""
    tool_name: str
    result: Any
    success: bool
    error: Optional[str] = None


class AgentResponse(BaseModel):
    """Final response from agent."""
    answer: str
    sources: List[str]
    confidence: float
    reasoning: str
    query: str
