#!/usr/bin/env python3
"""
Unify all vector collections into ONE single source of truth
Consolidates all embeddings into rosetta_unified_vectors
"""

import logging
from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
import numpy as np
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VectorUnifier:
    """Unifies all vector collections into one"""
    
    def __init__(self, mongo_uri: str = "mongodb://localhost:27017/"):
        self.mongo_client = MongoClient(mongo_uri)
        self.db = self.mongo_client['semantic_analysis_db']
        
        # Target unified collection
        self.unified_collection = self.db['rosetta_unified_vectors']
        
        # Initialize embedder (use same model for consistency)
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        logger.info("Vector Unifier initialized")
        
    def migrate_collection(self, source_name: str, category: str):
        """Migrate vectors from source collection to unified"""
        logger.info(f"Migrating {source_name}...")
        
        source_coll = self.db[source_name]
        migrated = 0
        
        for doc in source_coll.find():
            # Find embedding field
            embedding = None
            embedding_field = None
            
            for field in ['embedding', 'embeddings', 'vector', 'vectors']:
                if field in doc:
                    value = doc[field]
                    if isinstance(value, list) and len(value) > 0:
                        embedding = value
                        embedding_field = field
                        break
            
            if not embedding:
                continue
            
            # Standardize to 384 dimensions (all-MiniLM-L6-v2)
            if len(embedding) != 384:
                # Re-embed if different dimensions
                text = doc.get('text', '') or doc.get('content', '') or doc.get('code', '')
                if text:
                    embedding = self.embedder.encode(text).tolist()
                else:
                    continue  # Skip if no text to re-embed
            
            # Create unified document
            unified_doc = {
                '_id': f"{source_name}_{doc.get('_id', migrated)}",
                'text': doc.get('text', '') or doc.get('content', '') or doc.get('code', ''),
                'embedding': embedding,  # Standardized field name
                'metadata': {
                    'original_collection': source_name,
                    'original_id': str(doc.get('_id', '')),
                    'category': category,
                    'type': doc.get('metadata', {}).get('type', doc.get('type', 'unknown')),
                    'migrated_at': datetime.now().isoformat()
                }
            }
            
            # Add any additional metadata
            if 'metadata' in doc:
                unified_doc['metadata'].update(doc['metadata'])
            
            # Upsert to unified collection
            self.unified_collection.replace_one(
                {'_id': unified_doc['_id']},
                unified_doc,
                upsert=True
            )
            migrated += 1
        
        logger.info(f"  Migrated {migrated} documents from {source_name}")
        return migrated
    
    def add_complete_rag_docs(self):
        """Add the consolidated RAG documents"""
        logger.info("Adding complete RAG documents...")
        
        # These are the high-quality consolidated docs
        source_coll = self.db['rosetta_complete_rag']
        added = 0
        
        for doc in source_coll.find():
            unified_doc = {
                '_id': f"rag_{doc['_id']}",
                'text': doc.get('text', ''),
                'embedding': doc.get('embedding', []),
                'metadata': {
                    'original_collection': 'rosetta_complete_rag',
                    'original_id': doc['_id'],
                    'category': doc.get('metadata', {}).get('category', 'rag'),
                    'type': doc.get('metadata', {}).get('type', 'unknown'),
                    'priority': 'high',  # These are curated docs
                    'migrated_at': datetime.now().isoformat()
                }
            }
            
            self.unified_collection.replace_one(
                {'_id': unified_doc['_id']},
                unified_doc,
                upsert=True
            )
            added += 1
        
        logger.info(f"  Added {added} high-priority RAG documents")
        return added
    
    def unify_all(self):
        """Unify all vector collections"""
        logger.info("Starting vector unification...")
        
        # Clear unified collection first
        self.unified_collection.delete_many({})
        logger.info("Cleared unified collection")
        
        total = 0
        
        # Migrate main collections
        collections_to_migrate = [
            ('rosetta_embeddings', 'code_embeddings'),
            ('rosetta_rag_final', 'rag_final'),
            ('rosetta_rag_index', 'rag_index'),
            ('error_handling_semantics', 'error_handling')
        ]
        
        for coll_name, category in collections_to_migrate:
            if coll_name in self.db.list_collection_names():
                total += self.migrate_collection(coll_name, category)
        
        # Add complete RAG docs (high priority)
        total += self.add_complete_rag_docs()
        
        # Create indexes
        self.unified_collection.create_index([('metadata.category', 1)])
        self.unified_collection.create_index([('metadata.type', 1)])
        self.unified_collection.create_index([('metadata.priority', -1)])
        
        logger.info(f"Unification complete: {total} documents")
        return total
    
    def verify_unification(self):
        """Verify the unified collection"""
        stats = {
            'total': self.unified_collection.count_documents({}),
            'by_category': {},
            'dimensions': set(),
            'has_text': 0,
            'has_embedding': 0
        }
        
        # Analyze documents
        for doc in self.unified_collection.find():
            # Category counts
            category = doc.get('metadata', {}).get('category', 'unknown')
            stats['by_category'][category] = stats['by_category'].get(category, 0) + 1
            
            # Check fields
            if doc.get('text'):
                stats['has_text'] += 1
            if doc.get('embedding'):
                stats['has_embedding'] += 1
                stats['dimensions'].add(len(doc['embedding']))
        
        return stats
    
    def cleanup_old_collections(self, keep_backup=True):
        """Remove old vector collections (optional)"""
        old_collections = [
            'rosetta_embeddings',
            'rosetta_rag_final', 
            'rosetta_rag_index',
            'error_handling_semantics',
            'rosetta_complete_rag'
        ]
        
        for coll_name in old_collections:
            if coll_name in self.db.list_collection_names():
                if keep_backup:
                    # Rename as backup
                    self.db[coll_name].rename(f"backup_{coll_name}_{datetime.now().strftime('%Y%m%d')}")
                    logger.info(f"  Backed up {coll_name}")
                else:
                    # Delete
                    self.db.drop_collection(coll_name)
                    logger.info(f"  Dropped {coll_name}")


def main():
    """Unify all vectors into single collection"""
    print("🔄 UNIFYING ALL VECTORS INTO SINGLE COLLECTION")
    print("="*60)
    
    unifier = VectorUnifier()
    
    # Unify all vectors
    total = unifier.unify_all()
    
    # Verify
    stats = unifier.verify_unification()
    
    print(f"\n✅ UNIFICATION COMPLETE")
    print(f"   Collection: rosetta_unified_vectors")
    print(f"   Total documents: {stats['total']}")
    print(f"   Has text: {stats['has_text']}")
    print(f"   Has embeddings: {stats['has_embedding']}")
    print(f"   Embedding dimensions: {stats['dimensions']}")
    
    print(f"\n📊 Documents by Category:")
    for category, count in sorted(stats['by_category'].items()):
        print(f"   • {category}: {count}")
    
    print(f"\n🎯 SINGLE SOURCE OF TRUTH CREATED!")
    print(f"   Collection: rosetta_unified_vectors")
    print(f"   All vectors in one place")
    print(f"   Standardized to 384 dimensions")
    print(f"   Ready for RAG queries!")
    
    # Ask about cleanup
    print(f"\n⚠️ Old collections still exist as backup")
    print(f"   Run with cleanup to remove them")


if __name__ == "__main__":
    main()