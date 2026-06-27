"""Main entry point for the medical RAG agentic system."""

import logging
import json
import sys
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

from src.utils import initialize_system
from tests.evaluation import EvaluationFramework


def main():
    """Main function."""
    logger.info("Starting Medical RAG Agentic System")
    
    try:
        # Initialize system
        agent = initialize_system()
        
        # Option 1: Interactive mode
        print("\n" + "=" * 60)
        print("Medical RAG Agentic System - Interactive Mode")
        print("=" * 60)
        print("\nEnter your medical questions (type 'eval' to run evaluation, 'quit' to exit):\n")
        
        while True:
            query = input("Your question: ").strip()
            
            if query.lower() == 'quit':
                logger.info("Exiting system")
                break
            
            if query.lower() == 'eval':
                logger.info("Running full evaluation...")
                evaluator = EvaluationFramework(agent)
                results = evaluator.run_full_evaluation()
                
                # Save results
                results_path = Path("data/evaluation_results.json")
                results_path.parent.mkdir(exist_ok=True, parents=True)
                
                with open(results_path, 'w') as f:
                    json.dump(results, f, indent=2)
                
                logger.info(f"\n✓ Evaluation results saved to {results_path}")
                
                # Print summary
                print("\n" + "=" * 60)
                print("EVALUATION SUMMARY")
                print("=" * 60)
                stats = results["combined_statistics"]
                print(f"Total Queries: {stats['total_queries']}")
                print(f"Average Response Time: {stats['average_time_ms']:.2f}ms")
                print(f"Average Confidence: {stats['average_confidence']:.2f}")
                print(f"Average Relevance Score: {stats['average_relevance_score']:.2f}")
                print("=" * 60 + "\n")
                
                continue
            
            if query:
                print("\nProcessing...\n")
                result = agent.process_query(query)
                
                print(f"Response:\n{result['response']}\n")
                print(f"Confidence: {result['confidence']:.2f}")
                print(f"Sources: {', '.join(result['retrieved_sources'][:3])}")
                print(f"Processing Time: {result['processing_time']:.3f}s")
                print("-" * 60 + "\n")
    
    except KeyboardInterrupt:
        logger.info("\nSystem interrupted by user")
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
