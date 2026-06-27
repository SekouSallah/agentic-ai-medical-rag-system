"""Embeddings and vector database management."""

import os
import json
from typing import List, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings

from src.db import db_manager


class EmbeddingManager:
    """Manages embeddings and vector database operations."""
    
    def __init__(self, embedding_model: str = None, vector_db_path: str = None):
        if embedding_model is None:
            embedding_model = os.getenv('EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')
        if vector_db_path is None:
            vector_db_path = os.getenv('VECTOR_DB_PATH', 'data/vector_store')
        
        self.embedding_model_name = embedding_model
        self.vector_db_path = vector_db_path
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer(embedding_model)
        
        # Initialize Chroma vector database
        os.makedirs(vector_db_path, exist_ok=True)
        settings = Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=vector_db_path,
            anonymized_telemetry=False
        )
        self.chroma_client = chromadb.Client(settings)
        
        # Create or get collection
        self.collection = self.chroma_client.get_or_create_collection(
            name="medical_knowledge",
            metadata={"hnsw:space": "cosine"}
        )
    
    def embed_text(self, text: str) -> np.ndarray:
        """Embed a single text."""
        return self.embedding_model.encode(text, convert_to_numpy=True)
    
    def embed_texts(self, texts: List[str]) -> List[np.ndarray]:
        """Embed multiple texts."""
        return self.embedding_model.encode(texts, convert_to_numpy=True)
    
    def add_medical_documents(self):
        """Add medical documents from database to vector store."""
        with db_manager.get_session() as session:
            from src.db.models import Disease, Medication, Treatment, MedicalArticle
            
            documents = []
            metadatas = []
            ids = []
            
            # Add diseases
            diseases = session.query(Disease).all()
            for disease in diseases:
                doc_text = f"{disease.name}. {disease.description}"
                if disease.icd_code:
                    doc_text += f" (ICD Code: {disease.icd_code})"
                
                documents.append(doc_text)
                metadatas.append({
                    "type": "disease",
                    "name": disease.name,
                    "severity": disease.severity
                })
                ids.append(f"disease_{disease.id}")
            
            # Add medications
            medications = session.query(Medication).all()
            for med in medications:
                doc_text = f"{med.name}. {med.description}"
                if med.dosage:
                    doc_text += f" Dosage: {med.dosage}."
                if med.side_effects:
                    doc_text += f" Side effects: {med.side_effects}."
                
                documents.append(doc_text)
                metadatas.append({
                    "type": "medication",
                    "name": med.name
                })
                ids.append(f"medication_{med.id}")
            
            # Add treatments
            treatments = session.query(Treatment).all()
            for treatment in treatments:
                doc_text = f"{treatment.name}. {treatment.description}"
                if treatment.type:
                    doc_text += f" Type: {treatment.type}."
                
                documents.append(doc_text)
                metadatas.append({
                    "type": "treatment",
                    "name": treatment.name
                })
                ids.append(f"treatment_{treatment.id}")
            
            # Add articles
            articles = session.query(MedicalArticle).filter(
                MedicalArticle.embedded == False
            ).all()
            for article in articles:
                documents.append(f"{article.title}. {article.content}")
                metadatas.append({
                    "type": "article",
                    "title": article.title,
                    "source": article.source or "Unknown"
                })
                ids.append(f"article_{article.id}")
        
        # Add to vector store
        if documents:
            embeddings = self.embed_texts(documents)
            self.collection.add(
                embeddings=embeddings,
                metadatas=metadatas,
                documents=documents,
                ids=ids
            )
            print(f"Added {len(documents)} documents to vector store")
    
    def search(self, query: str, n_results: int = 5) -> Tuple[List[str], List[dict], List[float]]:
        """Search for similar documents."""
        query_embedding = self.embed_text(query)
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        documents = results['documents'][0] if results['documents'] else []
        metadatas = results['metadatas'][0] if results['metadatas'] else []
        distances = results['distances'][0] if results['distances'] else []
        
        # Convert distances to similarity scores (cosine distance to similarity)
        similarities = [1 - d for d in distances]
        
        return documents, metadatas, similarities
    
    def persist(self):
        """Persist vector database."""
        self.chroma_client.persist()
        print("Vector database persisted")


# Initialize embedding manager
embedding_manager = EmbeddingManager()
