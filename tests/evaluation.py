"""Evaluation system for medical RAG agent."""

import json
import time
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class EvaluationFramework:
    """Framework for evaluating RAG system performance."""
    
    def __init__(self, agent):
        self.agent = agent
        self.simple_queries = [
            "What is diabetes?",
            "Define fever",
            "What is pneumonia?",
            "What does asthma mean?",
            "Explain hypertension",
            "What are antibiotics?",
            "Define inflammation",
            "What is a vaccine?",
            "What is cholesterol?",
            "Define anemia?"
        ]
        
        self.complex_queries = [
            "I have persistent fever, cough, and chest pain for 3 days. What could be the diagnosis and what medications might be prescribed?",
            "Compare the symptoms of common cold and pneumonia, and explain why pneumonia is more dangerous",
            "A patient has fever and weakness. Analyze the possible diseases and recommend which doctor to visit",
            "What are the contraindications and side effects of Amoxicillin, and who should avoid taking it?",
            "Explain the relationship between diabetes and cardiovascular diseases, and what preventive measures exist",
            "I'm experiencing shortness of breath and chest discomfort. What are the possible causes and when should I seek emergency care?",
            "How does the immune system respond to bacterial infections like pneumonia?",
            "What lifestyle changes and medications are needed to manage Type 2 Diabetes effectively?",
            "Explain the difference between viral and bacterial infections and how treatments differ",
            "A patient has multiple allergies. How do doctors select safe medications considering contraindications?"
        ]
    
    def evaluate_response_quality(self, response: str, retrieved_sources: List[str]) -> Dict[str, Any]:
        """Evaluate the quality of a single response."""
        metrics = {
            "response_length": len(response),
            "has_sources": len(retrieved_sources) > 0,
            "num_sources": len(retrieved_sources),
            "clarity_score": 0.0,
            "completeness_score": 0.0,
            "relevance_score": 0.0
        }
        
        # Clarity score based on length and structure
        if len(response) > 300 and len(response) < 2000:
            metrics["clarity_score"] = 0.9
        elif len(response) > 100:
            metrics["clarity_score"] = 0.7
        else:
            metrics["clarity_score"] = 0.4
        
        # Completeness score based on source count
        if len(retrieved_sources) >= 5:
            metrics["completeness_score"] = 0.9
        elif len(retrieved_sources) >= 3:
            metrics["completeness_score"] = 0.7
        elif len(retrieved_sources) > 0:
            metrics["completeness_score"] = 0.5
        else:
            metrics["completeness_score"] = 0.2
        
        # Relevance is the average of clarity and completeness
        metrics["relevance_score"] = (metrics["clarity_score"] + metrics["completeness_score"]) / 2
        
        return metrics
    
    def run_simple_queries_evaluation(self) -> Dict[str, Any]:
        """Evaluate on simple queries."""
        logger.info("\n" + "=" * 60)
        logger.info("EVALUATING SIMPLE QUERIES (10 queries)")
        logger.info("=" * 60 + "\n")
        
        results = {
            "query_type": "simple",
            "total_queries": len(self.simple_queries),
            "queries": []
        }
        
        total_time = 0
        total_confidence = 0
        total_relevance = 0
        
        for i, query in enumerate(self.simple_queries, 1):
            logger.info(f"[{i}/10] Query: {query}")
            
            start_time = time.time()
            state = self.agent.process_query(query)
            elapsed_time = time.time() - start_time
            total_time += elapsed_time
            
            response = state.get("response", "")
            confidence = state.get("confidence", 0.0)
            sources = state.get("retrieved_sources", [])
            
            quality = self.evaluate_response_quality(response, sources)
            total_relevance += quality["relevance_score"]
            total_confidence += confidence
            
            results["queries"].append({
                "query": query,
                "response_preview": response[:150] + "..." if len(response) > 150 else response,
                "confidence": round(confidence, 2),
                "processing_time_ms": round(elapsed_time * 1000, 2),
                "num_sources": len(sources),
                "quality": quality
            })
            
            logger.info(f"  Time: {elapsed_time*1000:.1f}ms | Confidence: {confidence:.2f} | Sources: {len(sources)}")
            logger.info(f"  Response: {response[:100]}...\n")
        
        results["statistics"] = {
            "average_time_ms": round((total_time / len(self.simple_queries)) * 1000, 2),
            "average_confidence": round(total_confidence / len(self.simple_queries), 2),
            "average_relevance_score": round(total_relevance / len(self.simple_queries), 2),
            "total_time_ms": round(total_time * 1000, 2)
        }
        
        return results
    
    def run_complex_queries_evaluation(self) -> Dict[str, Any]:
        """Evaluate on complex queries."""
        logger.info("\n" + "=" * 60)
        logger.info("EVALUATING COMPLEX QUERIES (10 queries)")
        logger.info("=" * 60 + "\n")
        
        results = {
            "query_type": "complex",
            "total_queries": len(self.complex_queries),
            "queries": []
        }
        
        total_time = 0
        total_confidence = 0
        total_relevance = 0
        
        for i, query in enumerate(self.complex_queries, 1):
            logger.info(f"[{i}/10] Query: {query[:80]}...")
            
            start_time = time.time()
            state = self.agent.process_query(query)
            elapsed_time = time.time() - start_time
            total_time += elapsed_time
            
            response = state.get("response", "")
            confidence = state.get("confidence", 0.0)
            sources = state.get("retrieved_sources", [])
            
            quality = self.evaluate_response_quality(response, sources)
            total_relevance += quality["relevance_score"]
            total_confidence += confidence
            
            results["queries"].append({
                "query": query,
                "response_preview": response[:150] + "..." if len(response) > 150 else response,
                "confidence": round(confidence, 2),
                "processing_time_ms": round(elapsed_time * 1000, 2),
                "num_sources": len(sources),
                "quality": quality
            })
            
            logger.info(f"  Time: {elapsed_time*1000:.1f}ms | Confidence: {confidence:.2f} | Sources: {len(sources)}")
            logger.info(f"  Response: {response[:100]}...\n")
        
        results["statistics"] = {
            "average_time_ms": round((total_time / len(self.complex_queries)) * 1000, 2),
            "average_confidence": round(total_confidence / len(self.complex_queries), 2),
            "average_relevance_score": round(total_relevance / len(self.complex_queries), 2),
            "total_time_ms": round(total_time * 1000, 2)
        }
        
        return results
    
    def run_full_evaluation(self) -> Dict[str, Any]:
        """Run complete evaluation."""
        simple_results = self.run_simple_queries_evaluation()
        complex_results = self.run_complex_queries_evaluation()
        
        combined_stats = {
            "total_queries": 20,
            "simple_queries": 10,
            "complex_queries": 10,
            "average_time_ms": (
                (simple_results["statistics"]["total_time_ms"] + 
                 complex_results["statistics"]["total_time_ms"]) / 20
            ),
            "average_confidence": (
                (simple_results["statistics"]["average_confidence"] * 10 + 
                 complex_results["statistics"]["average_confidence"] * 10) / 20
            ),
            "average_relevance_score": (
                (simple_results["statistics"]["average_relevance_score"] * 10 + 
                 complex_results["statistics"]["average_relevance_score"] * 10) / 20
            )
        }
        
        return {
            "simple_queries": simple_results,
            "complex_queries": complex_results,
            "combined_statistics": combined_stats
        }
