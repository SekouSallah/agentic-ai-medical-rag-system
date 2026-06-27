"""Initialize the medical RAG system."""

import os
import logging
from src.db import db_manager
from src.core.embeddings import embedding_manager
from src.graph.agent import MedicalRAGAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def initialize_system():
    """Initialize the complete medical RAG system."""
    logger.info("=" * 50)
    logger.info("Initializing Medical RAG System")
    logger.info("=" * 50)
    
    # 1. Initialize database
    logger.info("\n1. Initializing database...")
    db_manager.init_db()
    
    # 2. Add medical data
    logger.info("2. Adding medical knowledge base...")
    with db_manager.get_session() as session:
        db_manager.add_medical_data(session)
    
    # 3. Setup embeddings
    logger.info("3. Setting up embeddings...")
    embedding_manager.add_medical_documents()
    embedding_manager.persist()
    
    # 4. Initialize agent
    logger.info("4. Initializing agent graph...")
    agent = MedicalRAGAgent()
    
    logger.info("\n" + "=" * 50)
    logger.info("✓ System initialized successfully!")
    logger.info("=" * 50 + "\n")
    
    return agent


def main():
    """Main entry point for testing."""
    agent = initialize_system()
    
    # Test queries
    test_queries = [
        "What is pneumonia?",
        "I have fever and cough, what could it be?",
        "Tell me about diabetes",
        "What are the side effects of Amoxicillin?"
    ]
    
    logger.info("Testing agent with sample queries...\n")
    
    for i, query in enumerate(test_queries, 1):
        logger.info(f"Query {i}: {query}")
        result = agent.process_query(query)
        logger.info(f"Response: {result['response'][:200]}...")
        logger.info(f"Confidence: {result['confidence']}")
        logger.info(f"Processing time: {result['processing_time']:.2f}s\n")


if __name__ == "__main__":
    main()
