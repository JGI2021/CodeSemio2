#!/usr/bin/env python3
"""
Unified RAG Configuration
Single source of truth for all RAG-related collections and settings
"""

# MongoDB Configuration
MONGO_URI = "mongodb://localhost:27017/"
DATABASE_NAME = "semantic_analysis_db"

# SINGLE UNIFIED VECTOR COLLECTION
# All scripts should use this collection for vectors
VECTOR_COLLECTION = "rosetta_unified_vectors"

# Embedding Model Configuration
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIMENSIONS = 384

# Old collections (deprecated - DO NOT USE)
DEPRECATED_COLLECTIONS = [
    "rosetta_complete_rag",
    "error_handling_semantics", 
    "rosetta_embeddings",
    "rosetta_rag_final",
    "rosetta_rag_index",
    "code_embeddings_advanced"
]

# Categories for documents
CATEGORIES = {
    "code_analysis": "Code analysis and patterns",
    "error_handling": "Error handling and logging",
    "container_semantics": "Container relationships and flow",
    "database_schema": "MongoDB collections and schema",
    "documentation": "System documentation",
    "execution": "Execution containers and flow",
    "business_rules": "Business rules and logic",
    "overview": "System overview and summary"
}

# Document priorities
PRIORITIES = {
    "high": 1,      # Curated, verified documents
    "medium": 2,    # Automatically extracted
    "low": 3        # Supplementary information
}

def get_vector_collection():
    """Get the unified vector collection"""
    from pymongo import MongoClient
    client = MongoClient(MONGO_URI)
    db = client[DATABASE_NAME]
    return db[VECTOR_COLLECTION]

def get_embedder():
    """Get the standard embedding model"""
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMBEDDING_MODEL)

def standardize_document(text, metadata=None, doc_id=None):
    """Standardize document format for the unified collection"""
    from datetime import datetime
    import hashlib
    
    if not doc_id:
        # Generate ID from text hash if not provided
        doc_id = hashlib.md5(text.encode()).hexdigest()[:16]
    
    doc = {
        "_id": doc_id,
        "text": text,
        "embedding": None,  # Will be filled by embedder
        "metadata": {
            "created_at": datetime.now().isoformat(),
            "category": "unknown",
            "type": "unknown",
            "priority": "medium"
        }
    }
    
    if metadata:
        doc["metadata"].update(metadata)
    
    return doc

# Usage message for scripts
USAGE_MESSAGE = """
⚠️ IMPORTANT: Use the unified vector collection!

from rag_config import (
    get_vector_collection,
    get_embedder,
    standardize_document,
    VECTOR_COLLECTION
)

# Get collection
collection = get_vector_collection()

# Get embedder
embedder = get_embedder()

# Create document
doc = standardize_document(
    text="Your text here",
    metadata={"category": "code_analysis", "type": "function"}
)

# Add embedding
doc["embedding"] = embedder.encode(doc["text"]).tolist()

# Save to unified collection
collection.insert_one(doc)
"""

if __name__ == "__main__":
    print("📦 RAG CONFIGURATION")
    print("="*60)
    print(f"Database: {DATABASE_NAME}")
    print(f"Collection: {VECTOR_COLLECTION}")
    print(f"Embedder: {EMBEDDING_MODEL}")
    print(f"Dimensions: {EMBEDDING_DIMENSIONS}")
    print("\n" + USAGE_MESSAGE)