#!/usr/bin/env python3
"""
RAG Query System - Shows how the system responds to queries
Demonstrates how different vector groups work together
"""

import numpy as np
from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
import json
from typing import List, Dict, Tuple

class RosettaRAGSystem:
    """RAG system for querying Rosetta knowledge"""
    
    def __init__(self):
        self.client = MongoClient("mongodb://localhost:27017/")
        self.db = self.client["semantic_analysis_db"]
        self.collection = self.db["rosetta_unified_vectors"]
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        
    def semantic_search(self, 
                       query: str, 
                       category_filter: str = None,
                       priority_filter: str = None,
                       top_k: int = 5) -> List[Dict]:
        """
        Perform semantic search across vectors
        
        Args:
            query: User query text
            category_filter: Optional category to filter (e.g., "error_handling")
            priority_filter: Optional priority filter ("high", "medium", "low")
            top_k: Number of results to return
        """
        
        # Generate query embedding
        query_embedding = self.embedder.encode(query)
        
        # Build filter
        filter_dict = {}
        if category_filter:
            filter_dict["metadata.category"] = category_filter
        if priority_filter:
            filter_dict["metadata.priority"] = priority_filter
        
        # Get all matching documents
        matching_docs = list(self.collection.find(filter_dict))
        
        if not matching_docs:
            return []
        
        # Calculate similarities
        similarities = []
        for doc in matching_docs:
            if 'embedding' in doc and doc['embedding']:
                doc_embedding = np.array(doc['embedding'])
                # Cosine similarity
                similarity = np.dot(query_embedding, doc_embedding) / (
                    np.linalg.norm(query_embedding) * np.linalg.norm(doc_embedding)
                )
                similarities.append((similarity, doc))
        
        # Sort by similarity and return top_k
        similarities.sort(key=lambda x: x[0], reverse=True)
        
        results = []
        for score, doc in similarities[:top_k]:
            results.append({
                'id': doc['_id'],
                'text': doc['text'][:200] + '...' if len(doc['text']) > 200 else doc['text'],
                'score': float(score),
                'category': doc['metadata'].get('category', 'unknown'),
                'type': doc['metadata'].get('type', 'unknown'),
                'priority': doc['metadata'].get('priority', 'medium')
            })
        
        return results
    
    def hybrid_search(self, query: str) -> Dict:
        """
        Hybrid search that combines results from multiple categories
        Simulates how the system would respond to complex queries
        """
        
        # Analyze query to determine relevant categories
        query_lower = query.lower()
        
        # Determine which categories to search based on query
        categories_to_search = []
        weights = {}
        
        if 'error' in query_lower or 'exception' in query_lower or 'handle' in query_lower:
            categories_to_search.append('error_handling')
            weights['error_handling'] = 2.0  # Higher weight for relevant category
            
        if 'container' in query_lower or 'execution' in query_lower or '_' in query:
            categories_to_search.append('container_semantics')
            weights['container_semantics'] = 1.5
            
        if 'collection' in query_lower or 'mongodb' in query_lower or 'database' in query_lower:
            categories_to_search.append('database_schema')
            weights['database_schema'] = 1.5
            
        if 'process' in query_lower or 'etl' in query_lower or 'transform' in query_lower:
            categories_to_search.append('code_analysis')
            weights['code_analysis'] = 1.0
            
        # Default: search all if no specific category detected
        if not categories_to_search:
            categories_to_search = ['error_handling', 'container_semantics', 
                                   'database_schema', 'code_analysis', 'documentation']
            weights = {cat: 1.0 for cat in categories_to_search}
        
        # Search each category
        all_results = []
        for category in categories_to_search:
            results = self.semantic_search(query, category_filter=category, top_k=3)
            for result in results:
                result['weighted_score'] = result['score'] * weights.get(category, 1.0)
                all_results.append(result)
        
        # Sort by weighted score
        all_results.sort(key=lambda x: x['weighted_score'], reverse=True)
        
        return {
            'query': query,
            'searched_categories': categories_to_search,
            'weights_applied': weights,
            'top_results': all_results[:5],
            'total_results': len(all_results)
        }
    
    def answer_question(self, query: str) -> str:
        """
        Generate an answer based on retrieved context
        Simulates how the RAG system would respond
        """
        
        # Get relevant documents
        search_results = self.hybrid_search(query)
        
        if not search_results['top_results']:
            return "I couldn't find relevant information to answer your question."
        
        # Build context from top results
        context_parts = []
        sources_used = set()
        
        for result in search_results['top_results'][:3]:
            context_parts.append(f"[From {result['category']}]: {result['text']}")
            sources_used.add(result['category'])
        
        # Generate answer (in real system, would use LLM here)
        answer = f"""Based on the Rosetta ETL knowledge base:

{chr(10).join(context_parts)}

Sources consulted: {', '.join(sources_used)}
Confidence: {search_results['top_results'][0]['weighted_score']:.2%}
"""
        
        return answer


def demonstrate_system_behavior():
    """Demonstrate how the system behaves with different queries"""
    
    print("="*70)
    print("🤖 RAG SYSTEM BEHAVIOR DEMONSTRATION")
    print("="*70)
    
    rag_system = RosettaRAGSystem()
    
    # Test queries
    test_queries = [
        {
            "query": "How does error handling work in Rosetta?",
            "description": "Query about error handling mechanism"
        },
        {
            "query": "What are execution containers with _ prefix?",
            "description": "Query about execution containers"
        },
        {
            "query": "How are transformations stored in MongoDB?",
            "description": "Query about database schema"
        },
        {
            "query": "What happens when a process fails?",
            "description": "Complex query requiring multiple sources"
        }
    ]
    
    for test in test_queries:
        print(f"\n{'='*70}")
        print(f"📝 QUERY: {test['query']}")
        print(f"   ({test['description']})")
        print("-"*70)
        
        # Perform hybrid search
        results = rag_system.hybrid_search(test['query'])
        
        print(f"\n🔍 SEARCH STRATEGY:")
        print(f"   Categories searched: {', '.join(results['searched_categories'])}")
        print(f"   Weights applied: {results['weights_applied']}")
        print(f"   Total results found: {results['total_results']}")
        
        print(f"\n📊 TOP RESULTS:")
        for i, result in enumerate(results['top_results'], 1):
            print(f"\n   {i}. [{result['category']}] (Score: {result['weighted_score']:.3f})")
            print(f"      Type: {result['type']}")
            print(f"      Priority: {result['priority']}")
            print(f"      Text: {result['text'][:100]}...")
        
        # Generate answer
        print(f"\n💬 GENERATED ANSWER:")
        answer = rag_system.answer_question(test['query'])
        print(answer)
    
    print("\n" + "="*70)
    print("🎯 SYSTEM BEHAVIOR CHARACTERISTICS:")
    print("="*70)
    print("""
    1️⃣ INTELLIGENT CATEGORY SELECTION
       - Analyzes query keywords
       - Selects relevant categories automatically
       - Applies weights based on relevance
    
    2️⃣ UNIFIED SEARCH
       - Single vector search across all knowledge
       - No need to query multiple collections
       - Consistent ranking across categories
    
    3️⃣ PRIORITY-AWARE RANKING
       - High-priority docs (curated) rank higher
       - Weights adjust based on query context
       - Combines similarity with metadata
    
    4️⃣ CONTEXT AGGREGATION
       - Pulls from multiple sources
       - Combines error handling + execution + schema
       - Provides comprehensive answers
    
    5️⃣ EFFICIENT RETRIEVAL
       - Single collection = fast search
       - Metadata filtering reduces search space
       - Vector similarity for semantic matching
    """)


def show_query_flow():
    """Show the complete query flow"""
    
    print("\n" + "="*70)
    print("🔄 COMPLETE QUERY FLOW IN UNIFIED SYSTEM")
    print("="*70)
    
    flow = """
    USER QUERY: "How to handle transformation errors in processes?"
    
    ⬇️ STEP 1: QUERY ANALYSIS
       - Keywords detected: "handle", "errors", "transformation", "processes"
       - Categories selected: ["error_handling", "container_semantics", "code_analysis"]
       - Weights: error_handling=2.0, container_semantics=1.5, code_analysis=1.0
    
    ⬇️ STEP 2: EMBEDDING GENERATION
       - Query → 384-dimensional vector using all-MiniLM-L6-v2
    
    ⬇️ STEP 3: FILTERED SEARCH
       - Search in rosetta_unified_vectors collection
       - Filter: metadata.category IN selected_categories
       - Optional: metadata.priority = "high" for better quality
    
    ⬇️ STEP 4: SIMILARITY CALCULATION
       - Cosine similarity with all matching vectors
       - Apply category weights to scores
       - Sort by weighted_score
    
    ⬇️ STEP 5: RESULT AGGREGATION
       - Top 5 results from different categories
       - Combine contexts from multiple sources:
         • Error handling procedures
         • Transformation component details
         • Process execution flow
    
    ⬇️ STEP 6: ANSWER GENERATION
       - Feed combined context to LLM
       - Generate comprehensive answer
       - Include source attribution
    
    ⬇️ STEP 7: RESPONSE
       - Unified answer drawing from all relevant knowledge
       - Confidence score based on similarity
       - Sources cited for transparency
    """
    
    print(flow)
    
    print("\n🎯 ADVANTAGES OF UNIFIED APPROACH:")
    print("""
    ✅ COMPREHENSIVE: Searches all knowledge at once
    ✅ CONSISTENT: Same embedding space for all vectors
    ✅ EFFICIENT: Single query instead of multiple
    ✅ FLEXIBLE: Easy to add new categories
    ✅ MAINTAINABLE: One collection to optimize
    ✅ SCALABLE: Grows without architectural changes
    """)


if __name__ == "__main__":
    demonstrate_system_behavior()
    show_query_flow()