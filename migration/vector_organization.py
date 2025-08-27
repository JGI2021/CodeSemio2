#!/usr/bin/env python3
"""
Show how different vector groups coexist in the unified collection
"""

from pymongo import MongoClient
import json
from collections import defaultdict

def analyze_vector_organization():
    """Analyze how vectors are organized in the unified collection"""
    
    client = MongoClient("mongodb://localhost:27017/")
    db = client["semantic_analysis_db"]
    collection = db["rosetta_unified_vectors"]
    
    print("="*70)
    print("🔍 HOW DIFFERENT VECTOR GROUPS COEXIST")
    print("="*70)
    
    # Analyze organization
    total = collection.count_documents({})
    print(f"\n📦 SINGLE COLLECTION: rosetta_unified_vectors")
    print(f"   Total vectors: {total}")
    
    print("\n" + "="*70)
    print("📊 VECTORS ARE ORGANIZED BY METADATA FIELDS:")
    print("="*70)
    
    # 1. BY CATEGORY (main grouping)
    print("\n1️⃣ BY CATEGORY (Primary Organization):")
    print("-" * 40)
    categories = defaultdict(list)
    
    for doc in collection.find({}, {"_id": 1, "metadata.category": 1, "metadata.type": 1}):
        category = doc.get("metadata", {}).get("category", "unknown")
        doc_type = doc.get("metadata", {}).get("type", "unknown")
        categories[category].append(doc_type)
    
    for cat, types in sorted(categories.items()):
        print(f"\n   📁 {cat.upper()} ({len(types)} vectors)")
        # Show unique types in this category
        unique_types = list(set(types))[:3]  # Show first 3 types
        for t in unique_types:
            count = types.count(t)
            print(f"      • {t}: {count} vectors")
    
    # 2. BY PRIORITY
    print("\n2️⃣ BY PRIORITY (Quality Level):")
    print("-" * 40)
    priority_pipeline = [
        {"$group": {
            "_id": "$metadata.priority",
            "count": {"$sum": 1}
        }}
    ]
    
    for result in collection.aggregate(priority_pipeline):
        priority = result["_id"] or "not set"
        print(f"   • {priority}: {result['count']} vectors")
    
    # 3. BY SOURCE
    print("\n3️⃣ BY ORIGINAL SOURCE:")
    print("-" * 40)
    source_pipeline = [
        {"$group": {
            "_id": "$metadata.original_collection",
            "count": {"$sum": 1}
        }}
    ]
    
    for result in collection.aggregate(source_pipeline):
        source = result["_id"] or "direct"
        if source != "None":
            print(f"   • From {source}: {result['count']} vectors")
    
    print("\n" + "="*70)
    print("🔎 HOW TO QUERY SPECIFIC VECTOR GROUPS:")
    print("="*70)
    
    examples = [
        {
            "name": "Get only error handling vectors",
            "query": {"metadata.category": "error_handling"}
        },
        {
            "name": "Get high priority vectors",
            "query": {"metadata.priority": "high"}
        },
        {
            "name": "Get MongoDB collection documentation",
            "query": {
                "metadata.category": "database_schema",
                "metadata.type": "mongodb_collection"
            }
        },
        {
            "name": "Get container semantics",
            "query": {"metadata.category": "container_semantics"}
        },
        {
            "name": "Get code analysis patterns",
            "query": {
                "metadata.category": "code_analysis",
                "metadata.type": {"$in": ["semantic_patterns", "domain_concepts"]}
            }
        }
    ]
    
    for example in examples:
        count = collection.count_documents(example["query"])
        print(f"\n📝 {example['name']}:")
        print(f"   Query: {json.dumps(example['query'], indent=6)}")
        print(f"   Results: {count} vectors")
    
    print("\n" + "="*70)
    print("🎯 ADVANTAGES OF UNIFIED COLLECTION:")
    print("="*70)
    print("""
    ✅ SINGLE SOURCE OF TRUTH
       - No confusion about which collection to query
       - All vectors in one place
    
    ✅ FLEXIBLE QUERYING
       - Filter by category for specific domains
       - Filter by priority for quality control
       - Combine filters for precise results
    
    ✅ EFFICIENT SEARCH
       - One vector similarity search across all knowledge
       - Can weight by priority in ranking
       - Single index for performance
    
    ✅ EASY MAINTENANCE
       - Update vectors in one place
       - Consistent embedding model (384 dimensions)
       - Simple backup and restore
    
    ✅ SCALABILITY
       - Add new categories without new collections
       - Metadata extensible for new fields
       - Single index optimization
    """)
    
    print("="*70)
    print("💡 METADATA STRUCTURE FOR EACH VECTOR:")
    print("="*70)
    
    # Show sample document structure
    sample = collection.find_one()
    if sample:
        print("""
    {
        "_id": "unique_identifier",
        "text": "The actual text content...",
        "embedding": [384-dimensional vector],
        "metadata": {
            "category": "error_handling",        # Main grouping
            "type": "error_flow",                # Specific type
            "priority": "high",                   # Quality level
            "original_collection": "source",     # Where it came from
            "created_at": "2024-01-15T10:00:00", # Timestamp
            "tags": ["rosetta", "etl"],         # Optional tags
            "source_file": "path/to/file.js"    # Optional source
        }
    }
    """)
    
    client.close()


def query_examples():
    """Show example queries for different use cases"""
    
    client = MongoClient("mongodb://localhost:27017/")
    db = client["semantic_analysis_db"]
    collection = db["rosetta_unified_vectors"]
    
    print("\n" + "="*70)
    print("🔍 EXAMPLE QUERIES FOR DIFFERENT USE CASES")
    print("="*70)
    
    use_cases = [
        {
            "name": "RAG for error handling",
            "description": "Get all error-related knowledge",
            "code": """
# Query for error handling
error_docs = collection.find({
    "metadata.category": "error_handling"
})

# Or with similarity search
query_embedding = embedder.encode("How to handle errors?")
error_docs = collection.find({
    "metadata.category": "error_handling"
}).sort([("embedding", query_embedding)])  # Pseudo-code for similarity
            """
        },
        {
            "name": "Understanding MongoDB schema",
            "description": "Get collection documentation",
            "code": """
# Query for specific collection info
dataprocess_info = collection.find_one({
    "metadata.category": "database_schema",
    "metadata.type": "mongodb_collection",
    "text": {"$regex": "dataprocesses"}
})
            """
        },
        {
            "name": "Get execution flow",
            "description": "Understanding execution containers",
            "code": """
# Query execution patterns
exec_patterns = collection.find({
    "$or": [
        {"metadata.category": "container_semantics"},
        {"metadata.type": "execution_container"}
    ]
})
            """
        }
    ]
    
    for use_case in use_cases:
        print(f"\n📋 {use_case['name']}")
        print(f"   {use_case['description']}")
        print(f"\n{use_case['code']}")
    
    client.close()


if __name__ == "__main__":
    analyze_vector_organization()
    query_examples()