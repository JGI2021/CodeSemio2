# 🏗️ Multi-Application Database Structure

## Database: `semantic_analysis`

### Overview
Generic database structure supporting multiple applications with complete isolation through `application_id` partitioning.

## 🎯 Key Features

- **Multi-Application Support**: Analyze multiple codebases independently
- **Application Isolation**: Each app's data is partitioned by `application_id`
- **Unified Structure**: Same schema for all applications
- **Cross-App Search**: Optional capability for comparative analysis
- **Scalable**: Add new applications without schema changes

## 📱 Applications Registry

### Collection: `applications`
```json
{
  "_id": "rosetta_etl",
  "application_id": "rosetta_etl",
  "name": "Rosetta ETL",
  "description": "ETL system for data transformation",
  "version": "1.0",
  "path": "/applications/rosetta_etl",
  "registered_at": "2025-01-27T...",
  "last_analysis": "2025-01-27T...",
  "statistics": {
    "total_files": 304,
    "total_vectors": 354,
    "languages": ["javascript"],
    "components": ["models", "controllers", "utils"],
    "business_rules": 3,
    "ontology_triples": 3
  },
  "status": "analyzed"
}
```

## 📦 Collections Structure

### 1. `vectors` - Unified Embeddings
**Purpose**: Store all embeddings with application isolation

```json
{
  "_id": "rosetta_etl_prog_config_js_a1b2c3d4",
  "application_id": "rosetta_etl",
  "content": "File content and metadata...",
  "embedding": [384-dimensional vector],
  "metadata": {
    "category": "program",
    "type": "javascript_module",
    "file_path": "/applications/rosetta_etl/src/config.js",
    "file_name": "config.js",
    "language": "javascript",
    "component": "configuration",
    "created_at": "ISO timestamp"
  }
}
```

**Indexes**:
- `application_id` - Fast filtering by application
- `metadata.category` - Filter by category
- `metadata.type` - Filter by type
- Compound: `(application_id, metadata.file_path)`

### 2. `ontology` - RDF/OWL Triples
**Purpose**: Store semantic ontology per application

```json
{
  "_id": "rosetta_etl_onto_0",
  "application_id": "rosetta_etl",
  "subject": "rosetta:DataTransformation",
  "predicate": "rdf:type",
  "object": "owl:Class",
  "context": "ETL operations",
  "created_at": "ISO timestamp"
}
```

**Indexes**:
- `application_id`
- `subject`, `predicate`, `object`
- Compound: `(application_id, subject, predicate, object)`

### 3. `business_rules` - Extracted Rules
**Purpose**: Business rules and logic per application

```json
{
  "_id": "rosetta_etl_rule_0",
  "application_id": "rosetta_etl",
  "rule_type": "transformation",
  "rule": "Data transformations must preserve original data integrity",
  "component": "transformation.js",
  "confidence": 0.95,
  "created_at": "ISO timestamp"
}
```

**Indexes**:
- `application_id`
- `rule_type`
- `component`

### 4. `analysis_metadata` - Analysis History
**Purpose**: Track analyses performed per application

```json
{
  "_id": "rosetta_etl_analysis_001",
  "application_id": "rosetta_etl",
  "analysis_type": "complete_semantic",
  "timestamp": "ISO timestamp",
  "models_used": ["CodeBERT", "all-MiniLM-L6-v2"],
  "vector_dimensions": 384,
  "results": {
    "vectors": 354,
    "ontology": 3,
    "business_rules": 3
  }
}
```

**Indexes**:
- `application_id`
- `analysis_type`
- `timestamp` (descending)

## 🔧 Usage Examples

### Register New Application
```python
from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017/')
db = client['semantic_analysis']

# Register new application
new_app = {
    "_id": "my_app",
    "application_id": "my_app",
    "name": "My Application",
    "description": "Description of my app",
    "version": "1.0",
    "registered_at": datetime.now().isoformat(),
    "status": "registered"
}

db.applications.insert_one(new_app)
```

### Query Vectors by Application
```python
# Get all vectors for Rosetta ETL
rosetta_vectors = db.vectors.find({
    "application_id": "rosetta_etl"
})

# Get only JavaScript files from Rosetta
js_files = db.vectors.find({
    "application_id": "rosetta_etl",
    "metadata.language": "javascript"
})
```

### Cross-Application Search
```python
# Find transformation logic across all applications
transformations = db.vectors.find({
    "metadata.category": "data_model",
    "$text": {"$search": "transformation"}
})

# Compare business rules between apps
rules = db.business_rules.find({
    "rule_type": "transformation",
    "application_id": {"$in": ["rosetta_etl", "embat_rc"]}
})
```

### Application Statistics
```python
# Get statistics for all applications
pipeline = [
    {"$group": {
        "_id": "$application_id",
        "total_vectors": {"$sum": 1}
    }},
    {"$lookup": {
        "from": "applications",
        "localField": "_id",
        "foreignField": "_id",
        "as": "app_info"
    }}
]

stats = db.vectors.aggregate(pipeline)
```

## 📊 Current Statistics

| Application | Vectors | Business Rules | Ontology Triples | Status |
|-------------|---------|----------------|------------------|---------|
| Rosetta ETL | 354 | 3 | 3 | Analyzed |
| EMBAT RC | 2 | 0 | 0 | Sample |

## 🚀 Adding New Applications

1. **Register Application**:
```python
app_id = register_application(
    name="New App",
    description="App description",
    version="1.0",
    path="/path/to/app"
)
```

2. **Analyze Code**:
```python
# Run semantic analysis
analyze_application(app_id, path)
```

3. **Store Results**:
```python
# Vectors, rules, ontology all tagged with app_id
store_vectors(app_id, vectors)
store_business_rules(app_id, rules)
store_ontology(app_id, triples)
```

## 🔒 Isolation Guarantees

- Every document has `application_id`
- Indexes ensure fast filtering
- No cross-contamination between apps
- Clear data ownership

## 📈 Scalability

- Add unlimited applications
- No schema changes needed
- Indexes optimized for partitioning
- Ready for sharding by `application_id`

## 🔄 Migration from Old Structure

- Old: 40+ chaotic collections
- New: 5 organized collections
- Old: Mixed data from different apps
- New: Clear application isolation

---

*Multi-application database created January 27, 2025*
*Part of the Semantic Analysis System Reorganization*