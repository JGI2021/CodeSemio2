# 📚 Clean Database Structure Documentation

## Database: `rosetta_semantic_clean`

### Overview
After the January 2025 reorganization, we migrated from a chaotic 40+ collection database to a clean, organized structure with only 4 essential collections.

## 🗄️ Collections

### 1. `vectors` (354 documents)
**Purpose**: Single source of truth for ALL embeddings

**Structure**:
```json
{
  "_id": "unique_identifier",
  "content": "Text content of the document",
  "embedding": [384-dimensional vector],
  "metadata": {
    "category": "program|documentation",
    "language": "javascript",
    "file_path": "/full/path/to/file",
    "file_name": "filename.js",
    "relative_path": "src/backend/...",
    "component_type": "model|controller|utility|config|test",
    "created_at": "ISO timestamp"
  }
}
```

**Contents**:
- 304 JavaScript programs from Rosetta ETL
- 50 documentation entries (error handling, containers, etc.)

### 2. `ontology` (3 documents)
**Purpose**: Store RDF/OWL ontology triples

**Structure**:
```json
{
  "_id": "triple_id",
  "subject": "URI or entity",
  "predicate": "relationship",
  "object": "URI or value",
  "context": "optional context"
}
```

### 3. `metadata` (1 document)
**Purpose**: System configuration and metadata

**Structure**:
```json
{
  "_id": "system_info",
  "database_version": "2.0",
  "created_at": "2025-01-27",
  "vector_model": "all-MiniLM-L6-v2",
  "vector_dimensions": 384,
  "total_vectors": 354,
  "structure": {
    "vectors": "description",
    "ontology": "description",
    "metadata": "description",
    "applications": "description"
  }
}
```

### 4. `applications` (1 document)
**Purpose**: Information about analyzed applications

**Structure**:
```json
{
  "_id": "rosetta_etl",
  "name": "Rosetta ETL",
  "version": "1.0",
  "description": "ETL system for data transformation",
  "analyzed_at": "ISO timestamp",
  "statistics": {
    "total_files": 304,
    "languages": ["javascript"],
    "components": ["models", "controllers", "utils", "config", "tests"]
  }
}
```

## 🔑 Indexes

### vectors collection:
- Compound index on `metadata.category` and `metadata.type`
- Enables fast filtering by category and type

### ontology collection:
- Compound index on `subject`, `predicate`, `object`
- Enables fast triple queries

## 📊 Statistics

| Metric | Old DB | New DB | Improvement |
|--------|--------|--------|-------------|
| Collections | 40 | 4 | -90% |
| Vector dimensions | Mixed (384/768) | 384 | Standardized |
| Duplicate data | 3x redundancy | None | -100% |
| Structure | Chaotic | Organized | Clean |

## 🔧 Usage Examples

### Query vectors by category:
```python
from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017/')
db = client['rosetta_semantic_clean']

# Get all JavaScript programs
programs = db.vectors.find({"metadata.category": "program"})

# Get documentation
docs = db.vectors.find({"metadata.category": "documentation"})
```

### Semantic search:
```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')
query = "How does error handling work?"
query_vector = model.encode(query)

# Find similar vectors (requires vector similarity implementation)
# This is where you'd use vector similarity search
```

## 🚀 Migration from Old Database

If you need to query the old database:
- Old DB: `semantic_analysis_db` (40+ collections)
- New DB: `rosetta_semantic_clean` (4 collections)

The migration script `create_clean_database.py` handles the transformation.

## 📝 Configuration File

Location: `/Users/javiergimeno/entornos/CodeSemio_v2/clean_db_config.json`

Contains:
- Database connection details
- Collection descriptions
- Index definitions
- Model specifications

## ✅ Benefits of Clean Structure

1. **Simplicity**: Easy to understand and maintain
2. **Performance**: Optimized indexes and structure
3. **Scalability**: Ready for growth without chaos
4. **Consistency**: Single standard for all data
5. **Maintainability**: Clear documentation and organization

---

*Clean database created on January 27, 2025*
*Part of the Rosetta ETL Semantic Model Reorganization*