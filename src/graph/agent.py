"""Medical RAG Agent Graph using LangGraph."""

import time
from typing import Literal
from datetime import datetime

try:
    from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
    from langchain_core.tools import tool
except Exception:
    class HumanMessage:
        def __init__(self, content: str):
            self.content = content

    class AIMessage:
        def __init__(self, content: str):
            self.content = content

    class ToolMessage:
        def __init__(self, content: str):
            self.content = content

    # Simple decorator passthrough for tools
    def tool(func=None, **kwargs):
        if func is None:
            def wrapper(f):
                return f
            return wrapper
        return func

try:
    from langgraph.graph import StateGraph, END
    from langgraph.prebuilt import ToolExecutor
except Exception:
    # Minimal StateGraph fallback implementing sequential node execution
    END = None

    class StateGraph:
        def __init__(self, state_type):
            self.nodes = {}
            self.entry = None
            self.edges = {}

        def add_node(self, name, func):
            self.nodes[name] = func

        def set_entry_point(self, name):
            self.entry = name

        def add_edge(self, src, dst):
            self.edges.setdefault(src, []).append(dst)

        def compile(self):
            # Return an object with invoke(state) running a linearized workflow
            graph = self
            class _Compiled:
                def invoke(self, state):
                    order = []
                    # Simple deterministic order if edges define a linear path
                    cur = graph.entry
                    visited = set()
                    while cur and cur not in visited:
                        visited.add(cur)
                        order.append(cur)
                        neighbors = graph.edges.get(cur, [])
                        cur = neighbors[0] if neighbors else None
                    # Execute nodes in order
                    for node_name in order:
                        func = graph.nodes.get(node_name)
                        if func:
                            state = func(state)
                    return state
            return _Compiled()

from src.core.config import llm_config
from src.core.state import AgentState
from src.core.embeddings import embedding_manager
from src.tools.medical_tools import medical_tools


class MedicalRAGAgent:
    """Medical RAG Agent using LangGraph."""
    
    def __init__(self):
        self.llm = llm_config.get_model()
        self.embedding_manager = embedding_manager
        self.tools = medical_tools
        self.start_time = None
    
    def _create_tools(self):
        """Create langchain tools."""
        
        @tool
        def search_medical_knowledge(query: str) -> dict:
            """Search medical knowledge base using RAG."""
            docs, metadata, scores = self.embedding_manager.search(query, n_results=5)
            return {
                "documents": docs,
                "metadata": metadata,
                "scores": scores
            }
        
        @tool
        def search_diseases(query: str) -> dict:
            """Search for diseases by name or symptoms."""
            results = self.tools.search_diseases(query, limit=5)
            return {"diseases": results}
        
        @tool
        def get_disease_info(disease_name: str) -> dict:
            """Get detailed information about a disease."""
            result = self.tools.get_disease_details(disease_name)
            if result:
                return {"disease": result}
            return {"error": f"Disease '{disease_name}' not found"}
        
        @tool
        def analyze_symptoms(symptoms: list) -> dict:
            """Analyze symptoms and find associated diseases."""
            results = self.tools.analyze_symptoms(symptoms)
            return {"possible_diseases": results}
        
        @tool
        def search_medications(query: str) -> dict:
            """Search for medications."""
            results = self.tools.search_medications(query, limit=5)
            return {"medications": results}
        
        @tool
        def check_medication_safety(medication_name: str, conditions: list = None) -> dict:
            """Check medication safety and contraindications."""
            return self.tools.check_medication_safety(medication_name, conditions)
        
        return [
            search_medical_knowledge,
            search_diseases,
            get_disease_info,
            analyze_symptoms,
            search_medications,
            check_medication_safety
        ]
    
    def _retrieval_node(self, state: dict) -> dict:
        """Node: Retrieve relevant medical knowledge."""
        query = state.get("query", "")
        
        # Search vector database
        docs, metadata, scores = self.embedding_manager.search(query, n_results=5)
        
        state["retrieved_docs"] = docs
        state["retrieved_sources"] = [m.get("name", "Unknown") for m in metadata]
        
        return state
    
    def _reasoning_node(self, state: dict) -> dict:
        """Node: Reason about the query and determine strategy."""
        query = state.get("query", "")
        retrieved_docs = state.get("retrieved_docs", [])
        
        context = "\n".join(retrieved_docs[:3]) if retrieved_docs else "No documents retrieved"
        
        reasoning_prompt = f"""
        You are a medical expert. Analyze this medical query and retrieved information.
        
        Query: {query}
        
        Retrieved Context:
        {context}
        
        Provide your reasoning about:
        1. What the query is asking
        2. What medical concepts are relevant
        3. Which tools would be most useful
        
        Be concise.
        """
        
        reasoning = self.llm.invoke([HumanMessage(content=reasoning_prompt)]).content
        state["reasoning"] = reasoning
        
        return state
    
    def _tool_selection_node(self, state: dict) -> dict:
        """Node: Determine which tools to use."""
        query = state.get("query", "").lower()
        reasoning = state.get("reasoning", "").lower()
        
        tools_to_use = []
        
        # Intelligent tool selection based on query
        if any(word in query for word in ["symptom", "symptôme", "feel", "pain"]):
            tools_to_use.append("analyze_symptoms")
        
        if any(word in query for word in ["disease", "condition", "maladie", "what is"]):
            tools_to_use.append("get_disease_info")
            tools_to_use.append("search_diseases")
        
        if any(word in query for word in ["medicine", "medication", "drug", "médicament"]):
            tools_to_use.append("search_medications")
            tools_to_use.append("check_medication_safety")
        
        if not tools_to_use:
            tools_to_use.append("search_medical_knowledge")
        
        state["tools_used"] = tools_to_use
        
        return state
    
    def _generation_node(self, state: dict) -> dict:
        """Node: Generate response based on all gathered information."""
        query = state.get("query", "")
        retrieved_docs = state.get("retrieved_docs", [])
        reasoning = state.get("reasoning", "")
        sources = state.get("retrieved_sources", [])
        
        context = "\n".join(retrieved_docs[:5]) if retrieved_docs else "No information retrieved"
        
        generation_prompt = f"""
        You are a helpful medical information assistant. Based on the query and medical knowledge:
        
        Query: {query}
        
        Medical Knowledge:
        {context}
        
        Your Reasoning:
        {reasoning}
        
        Provide a clear, accurate, and helpful response. Be careful to:
        - Provide evidence-based information
        - Mention when information comes from the knowledge base
        - Suggest consulting healthcare professionals for medical decisions
        - Keep the response clear and understandable
        
        Response:
        """
        
        response = self.llm.invoke([HumanMessage(content=generation_prompt)]).content
        state["response"] = response
        
        # Calculate confidence based on retrieved documents
        confidence = len(retrieved_docs) / 5.0 if retrieved_docs else 0.5
        state["confidence"] = min(confidence, 1.0)
        
        return state
    
    def _validation_node(self, state: dict) -> dict:
        """Node: Validate response quality."""
        response = state.get("response", "")
        
        # Check response quality
        if len(response) < 50:
            state["confidence"] -= 0.2
        
        if "error" in response.lower():
            state["confidence"] -= 0.1
        
        state["confidence"] = max(0.0, min(1.0, state["confidence"]))
        
        return state
    
    def build_graph(self):
        """Build the LangGraph workflow."""
        workflow = StateGraph(dict)
        
        # Add nodes
        workflow.add_node("retrieve", self._retrieval_node)
        workflow.add_node("reason", self._reasoning_node)
        workflow.add_node("select_tools", self._tool_selection_node)
        workflow.add_node("generate", self._generation_node)
        workflow.add_node("validate", self._validation_node)
        
        # Add edges
        workflow.set_entry_point("retrieve")
        workflow.add_edge("retrieve", "reason")
        workflow.add_edge("reason", "select_tools")
        workflow.add_edge("select_tools", "generate")
        workflow.add_edge("generate", "validate")
        workflow.add_edge("validate", END)
        
        return workflow.compile()
    
    def process_query(self, query: str) -> dict:
        """Process a medical query through the agent."""
        self.start_time = time.time()
        
        # Initialize state
        state = {
            "query": query,
            "messages": [HumanMessage(content=query)],
            "retrieved_docs": [],
            "retrieved_sources": [],
            "reasoning": "",
            "tools_used": [],
            "response": "",
            "confidence": 0.0,
            "timestamp": datetime.utcnow()
        }
        
        # Build and run graph
        graph = self.build_graph()
        final_state = graph.invoke(state)
        
        # Calculate processing time
        processing_time = time.time() - self.start_time
        final_state["processing_time"] = processing_time
        
        return final_state
