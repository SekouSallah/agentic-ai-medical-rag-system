"""Utility functions for the medical RAG system."""

import json
import time
from typing import Any, Dict, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def format_response(state: dict) -> dict:
    """Format agent state into a clean response."""
    return {
        "query": state.get("query"),
        "answer": state.get("response"),
        "confidence": round(state.get("confidence", 0.0), 2),
        "sources": state.get("retrieved_sources", []),
        "reasoning": state.get("reasoning", ""),
        "tools_used": state.get("tools_used", []),
        "processing_time_ms": round((state.get("processing_time", 0.0) * 1000), 2)
    }


def evaluate_response_quality(state: dict) -> dict:
    """Evaluate the quality of the agent's response."""
    response = state.get("response", "")
    sources = state.get("retrieved_sources", [])
    confidence = state.get("confidence", 0.0)
    
    quality_metrics = {
        "response_length": len(response),
        "num_sources": len(sources),
        "confidence": confidence,
        "quality_score": 0.0
    }
    
    # Calculate quality score
    quality = 0.0
    
    # Bonus for having sources
    if sources:
        quality += 0.3
    
    # Bonus for response length (good answers are usually longer)
    if len(response) > 200:
        quality += 0.3
    elif len(response) > 100:
        quality += 0.2
    
    # Bonus for confidence
    if confidence > 0.8:
        quality += 0.2
    elif confidence > 0.6:
        quality += 0.1
    
    # Malus for no response
    if not response or len(response) < 20:
        quality -= 0.2
    
    quality_metrics["quality_score"] = max(0.0, min(1.0, quality))
    
    return quality_metrics


def log_query_execution(query: str, state: dict, level: str = "INFO"):
    """Log query execution details."""
    log_entry = {
        "query": query,
        "confidence": state.get("confidence"),
        "processing_time_ms": round((state.get("processing_time", 0.0) * 1000), 2),
        "sources_count": len(state.get("retrieved_sources", [])),
        "tools_used": state.get("tools_used", [])
    }
    
    if level == "DEBUG":
        logger.debug(json.dumps(log_entry, indent=2))
    else:
        logger.info(json.dumps(log_entry, indent=2))


def benchmark_agent(agent, queries: List[str]) -> dict:
    """Benchmark agent performance on multiple queries."""
    results = {
        "total_queries": len(queries),
        "total_time": 0.0,
        "average_time": 0.0,
        "average_confidence": 0.0,
        "queries_results": []
    }
    
    for query in queries:
        state = agent.process_query(query)
        processing_time = state.get("processing_time", 0.0)
        confidence = state.get("confidence", 0.0)
        
        results["total_time"] += processing_time
        results["queries_results"].append({
            "query": query,
            "time_ms": round(processing_time * 1000, 2),
            "confidence": round(confidence, 2)
        })
    
    results["average_time"] = results["total_time"] / len(queries) if queries else 0
    results["average_confidence"] = sum(
        r["confidence"] for r in results["queries_results"]
    ) / len(queries) if queries else 0
    
    return results
