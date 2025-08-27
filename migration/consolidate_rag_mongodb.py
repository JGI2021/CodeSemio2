#!/usr/bin/env python3
"""
Consolidate all RAG documents into MongoDB
Ensures everything from the ontology is properly stored for RAG
"""

import json
import logging
from pathlib import Path
from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGConsolidator:
    """Consolidate all semantic knowledge into MongoDB RAG"""
    
    def __init__(self, mongo_uri: str = "mongodb://localhost:27017/"):
        self.mongo_client = MongoClient(mongo_uri)
        self.db = self.mongo_client['semantic_analysis_db']
        
        # Main consolidated collection
        self.main_collection = self.db['rosetta_complete_rag']
        
        # Initialize embedder
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        logger.info("RAG Consolidator initialized")
    
    def add_container_semantics(self):
        """Add container semantics to consolidated RAG"""
        logger.info("Adding container semantics...")
        
        # Load container semantics embeddings
        embeddings_file = 'container_semantics_embeddings.json'
        if not Path(embeddings_file).exists():
            logger.warning(f"File not found: {embeddings_file}")
            return 0
        
        with open(embeddings_file, 'r') as f:
            container_docs = json.load(f)
        
        added = 0
        for doc in container_docs:
            mongo_doc = {
                '_id': f"container_{doc['id']}",
                'text': doc['text'],
                'embedding': doc['embedding'],
                'metadata': {
                    **doc['metadata'],
                    'category': 'container_semantics'
                },
                'source': 'container_semantics_embeddings'
            }
            
            self.main_collection.replace_one(
                {'_id': mongo_doc['_id']},
                mongo_doc,
                upsert=True
            )
            added += 1
        
        logger.info(f"Added {added} container semantics documents")
        return added
    
    def add_execution_containers(self):
        """Add execution container documentation"""
        logger.info("Adding execution container documentation...")
        
        # Read the execution containers documentation
        exec_doc_file = 'EXECUTION_CONTAINERS.md'
        if not Path(exec_doc_file).exists():
            logger.warning(f"File not found: {exec_doc_file}")
            return 0
        
        with open(exec_doc_file, 'r') as f:
            content = f.read()
        
        # Split into sections
        sections = content.split('\n## ')
        documents = []
        
        for section in sections[1:]:  # Skip header
            lines = section.split('\n')
            title = lines[0].strip()
            text = '\n'.join(lines[1:]).strip()
            
            if text:
                doc = {
                    'id': f"exec_container_{title.lower().replace(' ', '_')}",
                    'text': f"{title}\n{text}",
                    'metadata': {
                        'type': 'execution_container',
                        'section': title,
                        'category': 'documentation'
                    }
                }
                documents.append(doc)
        
        # Add to MongoDB with embeddings
        added = 0
        for doc in documents:
            embedding = self.embedder.encode(doc['text'])
            
            mongo_doc = {
                '_id': doc['id'],
                'text': doc['text'],
                'embedding': embedding.tolist(),
                'metadata': doc['metadata'],
                'source': 'EXECUTION_CONTAINERS.md'
            }
            
            self.main_collection.replace_one(
                {'_id': mongo_doc['_id']},
                mongo_doc,
                upsert=True
            )
            added += 1
        
        logger.info(f"Added {added} execution container documents")
        return added
    
    def add_mongodb_collections_info(self):
        """Add MongoDB collections information"""
        logger.info("Adding MongoDB collections information...")
        
        collections_info = {
            'dataprocesses': 'ETL processes defined in Rosetta, contains diagram with nodes',
            'companies': 'Company information and ownership',
            'workspaces': 'Workspaces where all elements are stored',
            'datafunctions': 'Data loading and generation functions',
            'datagenerations': 'Data generation functions',
            'dataloads': 'Data loading functions',
            'transformations': 'Transformations between structures with business logic',
            'structures': 'Data field definitions and schemas',
            'sorts': 'Data sorting operations',
            'filters': 'Data filtering operations',
            'clusterings': 'Data grouping/clustering operations',
            'joins': 'Data join operations between datasets',
            'splits': 'Data splitting operations',
            'databaseconnections': 'Database connections used by Rosetta data functions',
            'folders': 'FTP and normal folders for planification definitions',
            'functions': 'Logical functions used by Rosetta',
            'manualmodifications': 'Manual data modifications',
            'planifications': 'Scheduled process executions',
            'planificationexecs': 'Planification execution records',
            'processexecs': 'Process execution records',
            'processnodeexecs': 'Individual node execution records',
            'users': 'System users',
            'logs': 'System logs for errors, warnings, and info'
        }
        
        documents = []
        for coll_name, description in collections_info.items():
            text = f"""
            MongoDB Collection: {coll_name}
            Description: {description}
            
            This collection is part of Rosetta ETL's data model.
            It stores {description.lower()}.
            Collection name in MongoDB: {coll_name}
            """
            
            doc = {
                'id': f"mongodb_collection_{coll_name}",
                'text': text.strip(),
                'metadata': {
                    'type': 'mongodb_collection',
                    'collection_name': coll_name,
                    'category': 'database_schema'
                }
            }
            documents.append(doc)
        
        # Add to MongoDB with embeddings
        added = 0
        for doc in documents:
            embedding = self.embedder.encode(doc['text'])
            
            mongo_doc = {
                '_id': doc['id'],
                'text': doc['text'],
                'embedding': embedding.tolist(),
                'metadata': doc['metadata'],
                'source': 'mongodb_collections_definition'
            }
            
            self.main_collection.replace_one(
                {'_id': mongo_doc['_id']},
                mongo_doc,
                upsert=True
            )
            added += 1
        
        logger.info(f"Added {added} MongoDB collection documents")
        return added
    
    def add_error_handling_docs(self):
        """Ensure error handling docs are in main collection"""
        logger.info("Adding error handling documents to main collection...")
        
        # Copy from error_handling_semantics collection
        error_docs = list(self.db['error_handling_semantics'].find())
        
        added = 0
        for doc in error_docs:
            mongo_doc = {
                '_id': f"error_{doc['_id']}",
                'text': doc['text'],
                'embedding': doc['embedding'],
                'metadata': {
                    **doc['metadata'],
                    'category': 'error_handling'
                },
                'source': 'error_handling_semantics'
            }
            
            self.main_collection.replace_one(
                {'_id': mongo_doc['_id']},
                mongo_doc,
                upsert=True
            )
            added += 1
        
        logger.info(f"Added {added} error handling documents")
        return added
    
    def add_semantic_patterns(self):
        """Add semantic patterns from CodeBERT analysis"""
        logger.info("Adding semantic patterns...")
        
        semantic_file = 'phase2_semantic/semantic_knowledge.json'
        if not Path(semantic_file).exists():
            logger.warning(f"File not found: {semantic_file}")
            return 0
        
        with open(semantic_file, 'r') as f:
            semantic = json.load(f)
        
        documents = []
        
        # Add discovered patterns
        patterns_text = "Semantic Patterns Discovered in Rosetta ETL:\n"
        for pattern, count in semantic.get('discovered_patterns', {}).items():
            patterns_text += f"- {pattern}: {count} occurrences\n"
        
        doc = {
            'id': 'semantic_patterns',
            'text': patterns_text,
            'metadata': {
                'type': 'semantic_patterns',
                'category': 'code_analysis'
            }
        }
        documents.append(doc)
        
        # Add domain concepts
        concepts_text = "Domain Concepts in Rosetta ETL:\n"
        for concept, count in semantic.get('domain_concepts', {}).items():
            concepts_text += f"- {concept}: {count} occurrences\n"
        
        doc = {
            'id': 'domain_concepts',
            'text': concepts_text,
            'metadata': {
                'type': 'domain_concepts',
                'category': 'code_analysis'
            }
        }
        documents.append(doc)
        
        # Add to MongoDB
        added = 0
        for doc in documents:
            embedding = self.embedder.encode(doc['text'])
            
            mongo_doc = {
                '_id': doc['id'],
                'text': doc['text'],
                'embedding': embedding.tolist(),
                'metadata': doc['metadata'],
                'source': 'semantic_knowledge.json'
            }
            
            self.main_collection.replace_one(
                {'_id': mongo_doc['_id']},
                mongo_doc,
                upsert=True
            )
            added += 1
        
        logger.info(f"Added {added} semantic pattern documents")
        return added
    
    def create_summary_document(self):
        """Create a comprehensive summary document"""
        logger.info("Creating summary document...")
        
        summary_text = """
        ROSETTA ETL COMPLETE SEMANTIC MODEL SUMMARY
        
        System Architecture:
        - 22 MongoDB collections storing all ETL components
        - Dynamic execution containers with pattern _<identifier>
        - Centralized error handling through commonFuncs.js
        - Comprehensive logging system with transaction tracking
        
        Key Components:
        1. DataProcesses: Main ETL process definitions with diagram nodes
        2. Transformations: Business logic for data mapping
        3. Structures: Data schemas and field definitions
        4. DataFunctions: Load and generation functions
        5. Execution tracking: ProcessExecs and ProcessNodeExecs
        
        Error Handling:
        - Try-catch blocks in all controllers
        - Controlled vs unknown error classification
        - HTTP status code mapping (400, 401, 404, 500, etc.)
        - Stack trace capture with file, line, function
        - Transaction ID tracking throughout
        
        Execution Containers:
        - Structure-based: _CustomerData, _OrderDetails
        - Process-based: _process_<id>
        - Component-based: _transform_<id>, _filter_<id>
        - Temporary: _temp_<id> for intermediate processing
        
        Semantic Patterns:
        - ASYNC_AWAIT_PATTERN: Asynchronous operations
        - TRANSFORM_PATTERN: Data transformation logic
        - FILTER_OPERATION: Data filtering
        - MAP_OPERATION: Array mapping
        - ERROR_HANDLING: Try-catch patterns
        
        This comprehensive model enables intelligent understanding
        and analysis of the Rosetta ETL system.
        """
        
        embedding = self.embedder.encode(summary_text)
        
        mongo_doc = {
            '_id': 'rosetta_complete_summary',
            'text': summary_text.strip(),
            'embedding': embedding.tolist(),
            'metadata': {
                'type': 'summary',
                'category': 'overview'
            },
            'source': 'system_summary'
        }
        
        self.main_collection.replace_one(
            {'_id': mongo_doc['_id']},
            mongo_doc,
            upsert=True
        )
        
        logger.info("Created summary document")
        return 1
    
    def consolidate_all(self):
        """Consolidate all RAG documents"""
        logger.info("Starting RAG consolidation...")
        
        total = 0
        total += self.add_container_semantics()
        total += self.add_execution_containers()
        total += self.add_mongodb_collections_info()
        total += self.add_error_handling_docs()
        total += self.add_semantic_patterns()
        total += self.create_summary_document()
        
        # Create index for vector search
        self.main_collection.create_index([('metadata.category', 1)])
        self.main_collection.create_index([('metadata.type', 1)])
        
        logger.info(f"Consolidation complete: {total} documents")
        return total
    
    def get_statistics(self):
        """Get statistics about the consolidated collection"""
        stats = {
            'total_documents': self.main_collection.count_documents({}),
            'by_category': {},
            'by_type': {}
        }
        
        # Count by category
        pipeline = [
            {'$group': {
                '_id': '$metadata.category',
                'count': {'$sum': 1}
            }}
        ]
        for result in self.main_collection.aggregate(pipeline):
            stats['by_category'][result['_id']] = result['count']
        
        # Count by type
        pipeline = [
            {'$group': {
                '_id': '$metadata.type',
                'count': {'$sum': 1}
            }}
        ]
        for result in self.main_collection.aggregate(pipeline):
            stats['by_type'][result['_id']] = result['count']
        
        return stats


def main():
    """Consolidate all RAG documents into MongoDB"""
    print("🔀 CONSOLIDATING RAG DOCUMENTS IN MONGODB")
    print("="*60)
    
    consolidator = RAGConsolidator()
    
    # Consolidate all documents
    total = consolidator.consolidate_all()
    
    # Get statistics
    stats = consolidator.get_statistics()
    
    print(f"\n✅ Consolidation Complete")
    print(f"   Total documents: {stats['total_documents']}")
    print(f"\n📊 Documents by Category:")
    for category, count in stats['by_category'].items():
        print(f"   • {category}: {count}")
    print(f"\n📊 Documents by Type:")
    for doc_type, count in stats['by_type'].items():
        print(f"   • {doc_type}: {count}")
    
    print(f"\n✅ Main collection: rosetta_complete_rag")
    print(f"   Ready for vector search and RAG queries!")


if __name__ == "__main__":
    main()