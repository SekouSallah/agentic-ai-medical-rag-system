"""Graph visualization and generation."""

import os
from pathlib import Path
from src.graph.agent import MedicalRAGAgent


def generate_graph_visualization():
    """Generate and save graph visualization."""
    agent = MedicalRAGAgent()
    graph = agent.build_graph()
    
    # Create visualization
    try:
        # Get PNG representation
        png_data = graph.get_graph().draw_mermaid_png()
        
        # Save to file
        output_dir = Path("data")
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / "graph_visualization.png"
        
        with open(output_path, 'wb') as f:
            f.write(png_data)
        
        print(f"✓ Graph visualization saved to {output_path}")
        
    except Exception as e:
        print(f"Note: Graph visualization requires graphviz. Error: {e}")
        
        # Fallback: Print graph structure
        print("\nGraph Structure (Mermaid):")
        print("```mermaid")
        print(graph.get_graph().draw_mermaid())
        print("```")


def print_graph_info():
    """Print graph information."""
    agent = MedicalRAGAgent()
    graph = agent.build_graph()
    
    print("\n" + "=" * 60)
    print("MEDICAL RAG AGENT GRAPH ARCHITECTURE")
    print("=" * 60)
    
    print("\nNodes:")
    print("  1. retrieve    - Vector similarity search over medical documents")
    print("  2. reason      - LLM analyzes query and retrieved context")
    print("  3. select_tools - Intelligent tool selection based on query type")
    print("  4. generate    - Generate comprehensive response with context")
    print("  5. validate    - Quality assurance and confidence scoring")
    
    print("\nEdges:")
    print("  retrieve → reason → select_tools → generate → validate → END")
    
    print("\nAvailable Tools:")
    print("  - search_medical_knowledge  : Vector search")
    print("  - search_diseases           : Database disease search")
    print("  - get_disease_info          : Detailed disease lookup")
    print("  - analyze_symptoms          : Symptom-to-disease matching")
    print("  - search_medications        : Medication search")
    print("  - check_medication_safety   : Safety verification")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    print_graph_info()
    generate_graph_visualization()
