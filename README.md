# 🚀 Rosetta ETL Semantic Model

## 📋 Overview

This repository contains the complete semantic model and RAG (Retrieval-Augmented Generation) system for **Rosetta ETL**, a comprehensive ETL (Extract, Transform, Load) platform. The project integrates multiple semantic analysis techniques to create a unified knowledge base for intelligent code understanding and querying.

## 🎯 Project Goals

1. **Semantic Understanding**: Deep analysis of Rosetta ETL's codebase using CodeBERT/GraphCodeBERT
2. **Knowledge Integration**: Unified OWL ontology combining code, documentation, and domain knowledge
3. **RAG System**: Vector-based retrieval system for intelligent querying
4. **Single Source of Truth**: Consolidated MongoDB collection for all semantic vectors

## 📊 Architecture

### Components

```
┌─────────────────────────────────────────────┐
│           Rosetta ETL Codebase              │
│         (304 JavaScript files)              │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│         Semantic Analysis Layer             │
│  • CodeBERT Pattern Detection               │
│  • Complexity Analysis                      │
│  • Domain Concept Extraction                │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│          OWL Ontology (RDF)                 │
│  • 2090+ RDF Triples                        │
│  • 169 Classes                              │
│  • 75 Properties                            │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│      MongoDB RAG Repository                 │
│  Collection: rosetta_unified_vectors        │
│  • 50+ documents with 384-dim vectors       │
│  • Organized by metadata categories         │
└─────────────────────────────────────────────┘
```

## 🗂️ Repository Structure

```
rosetta-semantic-model/
├── README.md                          # This file
├── docs/                              # Documentation
│   ├── ARCHITECTURE.md               # System architecture
│   ├── ONTOLOGY_DESIGN.md           # OWL ontology design
│   ├── RAG_SYSTEM.md                 # RAG system documentation
│   └── EXECUTION_CONTAINERS.md      # Execution containers guide
│
├── ontology/                          # OWL Ontology files
│   ├── rosetta_etl_complete.owl     # Complete ontology
│   └── schemas/                      # Ontology schemas
│
├── semantic_analysis/                 # Semantic analysis scripts
│   ├── codebert_analyzer.py         # CodeBERT analysis
│   ├── pattern_extractor.py         # Pattern extraction
│   └── complexity_analyzer.py       # Complexity metrics
│
├── rag_system/                        # RAG implementation
│   ├── rag_config.py                # Unified configuration
│   ├── rag_query_system.py          # Query system
│   ├── vector_unifier.py            # Vector consolidation
│   └── embeddings/                   # Embedding models
│
├── mongodb_integration/               # MongoDB integration
│   ├── consolidate_vectors.py       # Vector consolidation
│   ├── vector_organization.py       # Organization system
│   └── schemas/                      # Collection schemas
│
├── error_handling/                    # Error handling semantics
│   ├── error_handler_semantics.py   # Error handling model
│   └── logging_system.py            # Logging semantics
│
├── containers/                        # Container semantics
│   ├── execution_containers.py      # Execution containers
│   ├── container_relationships.py   # Container relationships
│   └── visualizations/              # Container diagrams
│
└── tests/                            # Test files
    ├── test_ontology.py             # Ontology tests
    ├── test_rag_system.py           # RAG tests
    └── test_queries.py              # Query tests
```

## 🚀 Key Features

### 1. **Unified Vector Repository**
- Single MongoDB collection: `rosetta_unified_vectors`
- 384-dimensional embeddings using `all-MiniLM-L6-v2`
- Metadata-based organization for efficient querying

### 2. **Comprehensive Ontology**
- 2090+ RDF triples capturing all system knowledge
- Complete MongoDB collection definitions (22 collections)
- Execution container semantics (`_NNNN` pattern)
- Error handling and logging system semantics

### 3. **Intelligent RAG System**
- Semantic search across all knowledge domains
- Category-aware querying with weighted scoring
- Priority-based ranking for quality control

### 4. **Semantic Analysis**
- 11 code patterns discovered (ASYNC_AWAIT, TRANSFORM, etc.)
- Business rules extraction
- Domain concept identification
- Complexity metrics

## 📦 MongoDB Collections Documented

### Core Collections
- `dataprocesses` - ETL process definitions
- `transformations` - Business logic transformations
- `structures` - Data schemas
- `datafunctions` - Load/generation functions

### Execution Collections
- `processexecs` - Process execution records
- `processnodeexecs` - Node execution records
- `planifications` - Scheduled executions

### Dynamic Execution Containers
- `_<structureName>` - Structure-based containers
- `_process_<id>` - Process execution containers
- `_transform_<id>` - Transformation results
- `_temp_<id>` - Temporary processing

## 🛠️ Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/rosetta-semantic-model.git
cd rosetta-semantic-model

# Install dependencies
pip install -r requirements.txt

# Configure MongoDB
export MONGO_URI="mongodb://localhost:27017/"
export DB_NAME="semantic_analysis_db"
```

## 🔧 Usage

### Query the RAG System

```python
from rag_system.rag_query_system import RosettaRAGSystem

# Initialize the system
rag = RosettaRAGSystem()

# Query for error handling
results = rag.semantic_search(
    query="How to handle transformation errors?",
    category_filter="error_handling",
    top_k=5
)

# Get comprehensive answer
answer = rag.answer_question("What are execution containers?")
```

### Access the Ontology

```python
from rdflib import Graph

# Load the ontology
g = Graph()
g.parse("ontology/rosetta_etl_complete.owl", format="xml")

# Query the ontology
for s, p, o in g.triples((None, RDF.type, OWL.Class)):
    print(s)
```

## 📈 Statistics

- **Total RDF Triples**: 2090+
- **Classes**: 169
- **Properties**: 75
- **MongoDB Vectors**: 50+ documents
- **Embedding Dimensions**: 384
- **Semantic Patterns**: 11
- **Business Rules**: 18+
- **MongoDB Collections**: 22

## 🔄 Recent Reorganization (January 2025)

### What We Did
1. **Consolidated Multiple Vector Collections** into single `rosetta_unified_vectors`
2. **Merged Ontologies** preserving all original knowledge + semantic enhancements
3. **Added Complete Error Handling** semantics and RAG documents
4. **Documented Execution Containers** with `_NNNN` pattern
5. **Created Unified RAG Configuration** for consistent usage

### Why It Matters
- **Single Source of Truth**: No confusion about which collection to query
- **Better Performance**: One optimized collection instead of many
- **Easier Maintenance**: Update vectors in one place
- **Comprehensive Answers**: Combines knowledge from all domains

## 📝 Documentation

- [Architecture Overview](docs/ARCHITECTURE.md)
- [Ontology Design](docs/ONTOLOGY_DESIGN.md)
- [RAG System Guide](docs/RAG_SYSTEM.md)
- [Execution Containers](docs/EXECUTION_CONTAINERS.md)

## 🤝 Contributing

Contributions are welcome! Please read our contributing guidelines and submit pull requests.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Authors

- **Javier Gimeno** - Initial work and reorganization

## 🙏 Acknowledgments

- CodeBERT/GraphCodeBERT for semantic analysis
- MongoDB for vector storage
- Sentence Transformers for embeddings
- RDFLib for ontology management

---

## 📊 Quick Stats Summary

| Component | Count |
|-----------|-------|
| JavaScript Files Analyzed | 304 |
| OWL Triples | 2090+ |
| Ontology Classes | 169 |
| MongoDB Collections | 22 |
| Vector Documents | 50+ |
| Embedding Dimensions | 384 |
| Semantic Patterns | 11 |

🚀 **Ready for intelligent querying and semantic understanding of Rosetta ETL!**