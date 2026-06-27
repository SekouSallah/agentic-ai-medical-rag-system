"""Embeddings and vector database management with lightweight fallback.

If heavy dependencies (numpy, sentence_transformers, chromadb) are available, they will be used.
Otherwise a simple in-memory tokenizer + cosine-similarity vector store is used for offline testing.
"""

import os
import json
from typing import List, Tuple

# Try to import heavy deps; if missing provide fallback implementations
try:
    import numpy as np
    from sentence_transformers import SentenceTransformer
    import chromadb
    from chromadb.config import Settings
    HAS_CHROMA = True
except Exception:
    np = None
    SentenceTransformer = None
    chromadb = None
    Settings = None
    HAS_CHROMA = False

from src.db import db_manager


def _simple_text_vector(text: str):
    """Convert text to a simple term-frequency vector (dict).
    Used only as a fallback when no embedding model is available.
    """
    tokens = [t.lower() for t in text.split()]
    vec = {}
    for t in tokens:
        vec[t] = vec.get(t, 0) + 1
    return vec


def _cosine_similarity_dict(a: dict, b: dict) -> float:
    # compute dot and norms
    dot = 0.0
    for k, v in a.items():
        dot += v * b.get(k, 0)
    norm_a = sum(v*v for v in a.values()) ** 0.5
    norm_b = sum(v*v for v in b.values()) ** 0.5
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


class EmbeddingManager:
    """Manages embeddings and vector database operations with fallback."""

    def __init__(self, embedding_model: str = None, vector_db_path: str = None):
        if embedding_model is None:
            embedding_model = os.getenv('EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')
        if vector_db_path is None:
            vector_db_path = os.getenv('VECTOR_DB_PATH', 'data/vector_store')

        self.embedding_model_name = embedding_model
        self.vector_db_path = vector_db_path

        # If heavy dependencies available, initialize them
        if SentenceTransformer and np is not None and HAS_CHROMA:
            self.embedding_model = SentenceTransformer(embedding_model)
            os.makedirs(vector_db_path, exist_ok=True)
            try:
                # Use new Chroma API (PersistentClient)
                self.chroma_client = chromadb.PersistentClient(path=vector_db_path)
            except Exception:
                # Fallback for older Chroma versions
                try:
                    from chromadb.config import Settings
                    settings = Settings(
                        chroma_db_impl="duckdb+parquet",
                        persist_directory=vector_db_path,
                        anonymized_telemetry=False
                    )
                    self.chroma_client = chromadb.Client(settings)
                except Exception:
                    self.chroma_client = None
            
            if self.chroma_client:
                self.collection = self.chroma_client.get_or_create_collection(
                    name="medical_knowledge",
                    metadata={"hnsw:space": "cosine"}
                )
                self._mode = 'chroma'
            else:
                # Fallback to in-memory if Chroma init fails
                self._mode = 'memory'
                self.collection = None
            # In chroma mode we rely on the external DB
        else:
            # Fallback in-memory store
            self._mode = 'inmemory'
            self.documents = []  # list of texts
            self.metadatas = []  # list of metadata dicts
            self.ids = []
            self.vectors = []  # list of dict vectors

    def embed_text(self, text: str):
        """Embed a single text."""
        if self._mode == 'chroma':
            return self.embedding_model.encode(text, convert_to_numpy=True)
        else:
            return _simple_text_vector(text)

    def embed_texts(self, texts: List[str]):
        """Embed multiple texts."""
        if self._mode == 'chroma':
            return self.embedding_model.encode(texts, convert_to_numpy=True)
        else:
            return [_simple_text_vector(t) for t in texts]

    def add_medical_documents(self):
        """Add medical documents from database to vector store or in-memory index."""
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

        # Add to vector store or in-memory
        if documents:
            if self._mode == 'chroma':
                embeddings = self.embed_texts(documents)
                self.collection.add(
                    embeddings=embeddings,
                    metadatas=metadatas,
                    documents=documents,
                    ids=ids
                )
                print(f"Added {len(documents)} documents to vector store")
            else:
                vecs = self.embed_texts(documents)
                self.documents.extend(documents)
                self.metadatas.extend(metadatas)
                self.ids.extend(ids)
                self.vectors.extend(vecs)
                print(f"Added {len(documents)} documents to in-memory vector store")

    def search(self, query: str, n_results: int = 5) -> Tuple[List[str], List[dict], List[float]]:
        """Search for similar documents."""
        if self._mode == 'chroma':
            query_embedding = self.embed_text(query)
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )
            documents = results['documents'][0] if results['documents'] else []
            metadatas = results['metadatas'][0] if results['metadatas'] else []
            distances = results['distances'][0] if results['distances'] else []
            similarities = [1 - d for d in distances]
            return documents, metadatas, similarities
        else:
            qv = self.embed_text(query)
            sims = []
            for v in self.vectors:
                sim = _cosine_similarity_dict(qv, v)
                sims.append(sim)
            # get top n_results indices
            ranked = sorted(range(len(sims)), key=lambda i: sims[i], reverse=True)[:n_results]
            documents = [self.documents[i] for i in ranked]
            metadatas = [self.metadatas[i] for i in ranked]
            similarities = [sims[i] for i in ranked]
            return documents, metadatas, similarities

    def persist(self):
        """Persist vector database if applicable."""
        if self._mode == 'chroma':
            # New Chroma API (PersistentClient) auto-persists; skip if no method
            if self.chroma_client and hasattr(self.chroma_client, 'persist'):
                try:
                    self.chroma_client.persist()
                    print("Vector database persisted")
                except Exception:
                    # New Chroma API doesn't need explicit persist
                    pass
            else:
                # New Chroma API auto-persists to the path
                print("Vector database auto-persisted (Chroma PersistentClient)")
        else:
            # Save in-memory index to disk
            os.makedirs(self.vector_db_path, exist_ok=True)
            path = os.path.join(self.vector_db_path, 'inmemory_index.json')
            with open(path, 'w') as f:
                json.dump({
                    'ids': self.ids,
                    'documents': self.documents,
                    'metadatas': self.metadatas
                }, f)
            print(f"In-memory vector index persisted to {path}")


# Initialize embedding manager
embedding_manager = EmbeddingManager()
