#!/usr/bin/env python3
"""Quick verification script for the medical RAG system."""

import sys
import time
from pathlib import Path

# Add project root
sys.path.insert(0, str(Path(__file__).parent))


def test_imports():
    """Test all imports."""
    print("=" * 60)
    print("1. Testing Imports")
    print("=" * 60)
    
    try:
        from src.db import db_manager
        print("✓ Database module imported")
        
        from src.core.embeddings import embedding_manager
        print("✓ Embeddings module imported")
        
        from src.core.config import llm_config
        print("✓ Config module imported")
        
        from src.tools.medical_tools import medical_tools
        print("✓ Tools module imported")
        
        from src.graph.agent import MedicalRAGAgent
        print("✓ Agent module imported")
        
        from tests.evaluation import EvaluationFramework
        print("✓ Evaluation module imported")
        
        return True
    except Exception as e:
        print(f"✗ Import error: {e}")
        return False


def test_database():
    """Test database functionality."""
    print("\n" + "=" * 60)
    print("2. Testing Database")
    print("=" * 60)
    
    try:
        from src.db import db_manager
        
        # Initialize
        db_manager.init_db()
        print("✓ Database initialized")
        
        # Add data
        with db_manager.get_session() as session:
            db_manager.add_medical_data(session)
        print("✓ Medical data loaded")
        
        # Query test
        with db_manager.get_session() as session:
            from src.db.models import Disease
            count = session.query(Disease).count()
            print(f"✓ Database contains {count} diseases")
        
        return True
    except Exception as e:
        print(f"✗ Database error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_medical_tools():
    """Test medical tools."""
    print("\n" + "=" * 60)
    print("3. Testing Medical Tools")
    print("=" * 60)
    
    try:
        from src.tools.medical_tools import medical_tools
        
        # Test disease search
        results = medical_tools.search_diseases("pneumonia")
        if results:
            print(f"✓ Disease search works ({len(results)} results)")
        
        # Test disease details
        details = medical_tools.get_disease_details("Pneumonia")
        if details:
            print(f"✓ Disease details retrieval works")
        
        # Test medication search
        meds = medical_tools.search_medications("amoxicillin")
        if meds:
            print(f"✓ Medication search works ({len(meds)} results)")
        
        return True
    except Exception as e:
        print(f"✗ Tools error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_embeddings():
    """Test embeddings."""
    print("\n" + "=" * 60)
    print("4. Testing Embeddings")
    print("=" * 60)
    
    try:
        from src.core.embeddings import embedding_manager
        
        # Add documents
        embedding_manager.add_medical_documents()
        print("✓ Documents vectorized and added")
        
        # Test search
        docs, metadata, scores = embedding_manager.search("fever", n_results=3)
        if docs:
            print(f"✓ Vector search works ({len(docs)} results)")
            print(f"  Top result: {docs[0][:50]}...")
        
        return True
    except Exception as e:
        print(f"✗ Embeddings error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_agent():
    """Test agent."""
    print("\n" + "=" * 60)
    print("5. Testing Agent")
    print("=" * 60)
    
    try:
        from src.graph.agent import MedicalRAGAgent
        
        agent = MedicalRAGAgent()
        print("✓ Agent initialized")
        
        # Build graph
        graph = agent.build_graph()
        print("✓ Graph built")
        
        # Test query
        print("  Processing test query: 'What is fever?'...")
        start = time.time()
        result = agent.process_query("What is fever?")
        elapsed = time.time() - start
        
        if result.get("response"):
            print(f"✓ Agent processed query in {elapsed:.2f}s")
            print(f"  Confidence: {result.get('confidence', 0):.2f}")
            print(f"  Response preview: {result['response'][:100]}...")
        else:
            print("✗ No response generated")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Agent error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n")
    print("🏥 Medical RAG Agentic System - Verification Script")
    print("=" * 60)
    
    results = {
        "imports": test_imports(),
        "database": test_database(),
        "tools": test_medical_tools(),
        "embeddings": test_embeddings(),
        "agent": test_agent()
    }
    
    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name.upper():<15} {status}")
    
    print("=" * 60)
    print(f"Result: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✓ System is ready to use!")
        return 0
    else:
        print(f"\n✗ {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
