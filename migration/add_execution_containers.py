#!/usr/bin/env python3
"""
Add Execution Container Semantics to OWL Ontology
These are the dynamic MongoDB collections created during process execution
Named with pattern: _<structure_name> or _<process_id>
"""

import logging
import json
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, URIRef
from rdflib.namespace import XSD
from typing import Dict, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ExecutionContainerEnhancer:
    """Add execution container semantics to ontology"""
    
    def __init__(self, owl_path: str):
        # Load existing ontology
        logger.info(f"Loading ontology from: {owl_path}")
        self.graph = Graph()
        self.graph.parse(owl_path, format="xml")
        
        # Define namespaces
        self.ROSETTA = Namespace("http://codesemio.com/ontology/rosetta-etl#")
        self.EXEC = Namespace("http://codesemio.com/ontology/execution#")
        self.CONTAINER = Namespace("http://codesemio.com/ontology/container#")
        
        # Bind prefixes
        self.graph.bind("rosetta", self.ROSETTA)
        self.graph.bind("exec", self.EXEC)
        self.graph.bind("container", self.CONTAINER)
        self.graph.bind("owl", OWL)
        self.graph.bind("rdfs", RDFS)
        
    def add_execution_container_classes(self):
        """Add execution container specific classes"""
        logger.info("Adding execution container classes...")
        
        # Main ExecutionContainer class
        exec_container = self.EXEC.ExecutionContainer
        self.graph.add((exec_container, RDF.type, OWL.Class))
        self.graph.add((exec_container, RDFS.label, Literal("Execution Container")))
        self.graph.add((exec_container, RDFS.comment, 
                       Literal("Dynamic MongoDB collection created during process execution with pattern _<name>")))
        
        # Execution container types
        container_types = {
            'ProcessExecutionContainer': {
                'description': 'Container for complete process execution data (_process_NNNN)',
                'pattern': '_process_[0-9]+',
                'example': '_process_5eb450ec9718c439444f13bf'
            },
            'StructureExecutionContainer': {
                'description': 'Container for structure-specific execution data (_structureName)',
                'pattern': '_[structureName]',
                'example': '_CustomerData'
            },
            'TransformationExecutionContainer': {
                'description': 'Container for transformation results (_transform_NNNN)',
                'pattern': '_transform_[0-9]+',
                'example': '_transform_60a12b3c4d5e6f789'
            },
            'FilterExecutionContainer': {
                'description': 'Container for filtered data (_filter_NNNN)',
                'pattern': '_filter_[0-9]+',
                'example': '_filter_60a12b3c4d5e6f789'
            },
            'SortExecutionContainer': {
                'description': 'Container for sorted data with index (_sort_NNNN)',
                'pattern': '_sort_[0-9]+',
                'example': '_sort_60a12b3c4d5e6f789'
            },
            'JoinExecutionContainer': {
                'description': 'Container for joined data results (_join_NNNN)',
                'pattern': '_join_[0-9]+',
                'example': '_join_60a12b3c4d5e6f789'
            },
            'ClusteringExecutionContainer': {
                'description': 'Container for clustered/grouped data (_cluster_NNNN)',
                'pattern': '_cluster_[0-9]+',
                'example': '_cluster_60a12b3c4d5e6f789'
            },
            'SplitExecutionContainer': {
                'description': 'Container for split data results (_split_NNNN)',
                'pattern': '_split_[0-9]+',
                'example': '_split_60a12b3c4d5e6f789'
            },
            'TemporaryExecutionContainer': {
                'description': 'Temporary container during processing (_temp_NNNN)',
                'pattern': '_temp_[0-9]+',
                'example': '_temp_60a12b3c4d5e6f789'
            }
        }
        
        added = 3  # Base ExecutionContainer class
        
        for container_type, info in container_types.items():
            uri = self.EXEC[container_type]
            self.graph.add((uri, RDF.type, OWL.Class))
            self.graph.add((uri, RDFS.subClassOf, exec_container))
            self.graph.add((uri, RDFS.label, Literal(container_type)))
            self.graph.add((uri, RDFS.comment, Literal(info['description'])))
            
            # Add pattern and example as properties
            self.graph.add((uri, self.EXEC.namingPattern, Literal(info['pattern'])))
            self.graph.add((uri, self.EXEC.exampleName, Literal(info['example'])))
            added += 6
        
        logger.info(f"Added {added} execution container class triples")
        return added
    
    def add_execution_properties(self):
        """Add execution-related properties"""
        logger.info("Adding execution properties...")
        
        properties = {
            'packageId': {
                'type': 'DatatypeProperty',
                'description': 'Unique identifier for a process execution package',
                'domain': self.EXEC.ExecutionContainer,
                'range': XSD.string
            },
            'executionId': {
                'type': 'DatatypeProperty',
                'description': 'Reference to the ProcessExec that created this container',
                'domain': self.EXEC.ExecutionContainer,
                'range': XSD.string
            },
            'containerName': {
                'type': 'DatatypeProperty',
                'description': 'The MongoDB collection name (e.g., _CustomerData)',
                'domain': self.EXEC.ExecutionContainer,
                'range': XSD.string
            },
            'createdAt': {
                'type': 'DatatypeProperty',
                'description': 'Timestamp when the execution container was created',
                'domain': self.EXEC.ExecutionContainer,
                'range': XSD.dateTime
            },
            'recordCount': {
                'type': 'DatatypeProperty',
                'description': 'Number of records in the execution container',
                'domain': self.EXEC.ExecutionContainer,
                'range': XSD.integer
            },
            'sourceStructure': {
                'type': 'ObjectProperty',
                'description': 'Reference to the Structure that defines this container schema',
                'domain': self.EXEC.ExecutionContainer,
                'range': self.ROSETTA.Structure
            },
            'generatedBy': {
                'type': 'ObjectProperty',
                'description': 'The process component that generated this container',
                'domain': self.EXEC.ExecutionContainer,
                'range': self.ROSETTA.ProcessComponent
            },
            'usedBy': {
                'type': 'ObjectProperty',
                'description': 'Process components that consume data from this container',
                'domain': self.EXEC.ExecutionContainer,
                'range': self.ROSETTA.ProcessComponent
            },
            'hasIndex': {
                'type': 'DatatypeProperty',
                'description': 'MongoDB index created on this container (e.g., SORT_<id>)',
                'domain': self.EXEC.ExecutionContainer,
                'range': XSD.string
            },
            'isTemporary': {
                'type': 'DatatypeProperty',
                'description': 'Whether this container is temporary and will be deleted after execution',
                'domain': self.EXEC.ExecutionContainer,
                'range': XSD.boolean
            }
        }
        
        added = 0
        for prop_name, prop_info in properties.items():
            prop_uri = self.EXEC[prop_name]
            
            if prop_info['type'] == 'DatatypeProperty':
                self.graph.add((prop_uri, RDF.type, OWL.DatatypeProperty))
            else:
                self.graph.add((prop_uri, RDF.type, OWL.ObjectProperty))
                
            self.graph.add((prop_uri, RDFS.label, Literal(prop_name)))
            self.graph.add((prop_uri, RDFS.comment, Literal(prop_info['description'])))
            self.graph.add((prop_uri, RDFS.domain, prop_info['domain']))
            self.graph.add((prop_uri, RDFS.range, prop_info['range']))
            added += 5
        
        logger.info(f"Added {added} execution property triples")
        return added
    
    def add_execution_lifecycle(self):
        """Add execution lifecycle semantics"""
        logger.info("Adding execution lifecycle semantics...")
        
        # Lifecycle class
        lifecycle_class = self.EXEC.ExecutionLifecycle
        self.graph.add((lifecycle_class, RDF.type, OWL.Class))
        self.graph.add((lifecycle_class, RDFS.label, Literal("Execution Lifecycle")))
        self.graph.add((lifecycle_class, RDFS.comment, 
                       Literal("Describes the lifecycle of execution containers")))
        
        # Lifecycle stages
        stages = {
            'Creation': 'Container is created when process execution starts',
            'Population': 'Data is loaded or generated into the container',
            'Processing': 'Container data is transformed, filtered, or manipulated',
            'Consumption': 'Other components read data from the container',
            'Persistence': 'Container is persisted for future use or debugging',
            'Cleanup': 'Temporary containers are deleted after execution'
        }
        
        added = 3  # Lifecycle class
        
        for stage_name, description in stages.items():
            stage_uri = self.EXEC[f"Lifecycle_{stage_name}"]
            self.graph.add((stage_uri, RDF.type, self.EXEC.LifecycleStage))
            self.graph.add((stage_uri, RDFS.label, Literal(stage_name)))
            self.graph.add((stage_uri, RDFS.comment, Literal(description)))
            added += 3
        
        logger.info(f"Added {added} lifecycle triples")
        return added
    
    def add_execution_patterns(self):
        """Add common execution patterns"""
        logger.info("Adding execution patterns...")
        
        # Execution pattern class
        pattern_class = self.EXEC.ExecutionPattern
        self.graph.add((pattern_class, RDF.type, OWL.Class))
        self.graph.add((pattern_class, RDFS.label, Literal("Execution Pattern")))
        self.graph.add((pattern_class, RDFS.comment, 
                       Literal("Common patterns for execution container usage")))
        
        patterns = {
            'PipelinePattern': {
                'description': 'Data flows through containers in pipeline: _load -> _transform -> _filter -> _output',
                'example': '_CustomerData -> _TransformedCustomers -> _ActiveCustomers -> _FinalReport'
            },
            'ForkJoinPattern': {
                'description': 'Data splits into multiple containers and joins back',
                'example': '_MainData -> (_Branch1, _Branch2) -> _JoinedResult'
            },
            'IterativePattern': {
                'description': 'Container is processed multiple times with different parameters',
                'example': '_InitialData -> _Iteration1 -> _Iteration2 -> _FinalResult'
            },
            'CachePattern': {
                'description': 'Container persists between executions for performance',
                'example': '_CachedLookupData used across multiple process runs'
            },
            'StagePattern': {
                'description': 'Containers represent distinct processing stages',
                'example': '_RawData -> _CleanedData -> _ValidatedData -> _EnrichedData'
            }
        }
        
        added = 3  # Pattern class
        
        for pattern_name, info in patterns.items():
            pattern_uri = self.EXEC[pattern_name]
            self.graph.add((pattern_uri, RDF.type, pattern_class))
            self.graph.add((pattern_uri, RDFS.label, Literal(pattern_name)))
            self.graph.add((pattern_uri, RDFS.comment, Literal(info['description'])))
            self.graph.add((pattern_uri, self.EXEC.patternExample, Literal(info['example'])))
            added += 4
        
        logger.info(f"Added {added} execution pattern triples")
        return added
    
    def add_execution_relationships(self):
        """Add relationships between execution containers and other elements"""
        logger.info("Adding execution container relationships...")
        
        relationships = {
            'createsExecutionContainer': {
                'domain': self.ROSETTA.ProcessComponent,
                'range': self.EXEC.ExecutionContainer,
                'description': 'Process component creates execution container during runtime'
            },
            'readsFromContainer': {
                'domain': self.ROSETTA.ProcessComponent,
                'range': self.EXEC.ExecutionContainer,
                'description': 'Process component reads data from execution container'
            },
            'writesToContainer': {
                'domain': self.ROSETTA.ProcessComponent,
                'range': self.EXEC.ExecutionContainer,
                'description': 'Process component writes data to execution container'
            },
            'containsExecutionData': {
                'domain': self.EXEC.ExecutionContainer,
                'range': self.ROSETTA.Structure,
                'description': 'Container holds data conforming to a structure'
            },
            'belongsToExecution': {
                'domain': self.EXEC.ExecutionContainer,
                'range': self.ROSETTA.ProcessExecs,
                'description': 'Container belongs to a specific process execution'
            },
            'chainedWith': {
                'domain': self.EXEC.ExecutionContainer,
                'range': self.EXEC.ExecutionContainer,
                'description': 'Container is chained with another in pipeline'
            }
        }
        
        added = 0
        for rel_name, rel_info in relationships.items():
            rel_uri = self.EXEC[rel_name]
            self.graph.add((rel_uri, RDF.type, OWL.ObjectProperty))
            self.graph.add((rel_uri, RDFS.label, Literal(rel_name)))
            self.graph.add((rel_uri, RDFS.comment, Literal(rel_info['description'])))
            self.graph.add((rel_uri, RDFS.domain, rel_info['domain']))
            self.graph.add((rel_uri, RDFS.range, rel_info['range']))
            added += 5
        
        logger.info(f"Added {added} relationship triples")
        return added
    
    def enhance_ontology(self):
        """Add all execution container enhancements"""
        logger.info("Enhancing ontology with execution container semantics...")
        
        initial_count = len(self.graph)
        total_added = 0
        
        # Add all enhancements
        total_added += self.add_execution_container_classes()
        total_added += self.add_execution_properties()
        total_added += self.add_execution_lifecycle()
        total_added += self.add_execution_patterns()
        total_added += self.add_execution_relationships()
        
        final_count = len(self.graph)
        logger.info(f"Ontology enhanced: {initial_count} -> {final_count} triples (+{total_added})")
        
        return final_count
    
    def save(self, output_path: str):
        """Save enhanced ontology"""
        logger.info(f"Saving enhanced ontology to: {output_path}")
        self.graph.serialize(destination=output_path, format='xml')
        logger.info(f"Saved {len(self.graph)} triples")
    
    def generate_documentation(self):
        """Generate documentation about execution containers"""
        doc = """
# Execution Containers in Rosetta ETL

## Overview
Execution containers are dynamic MongoDB collections created during process execution.
They follow the naming pattern `_<identifier>` where identifier can be:
- Structure name (e.g., `_CustomerData`)
- Process ID (e.g., `_process_5eb450ec9718c439444f13bf`)
- Component ID with type (e.g., `_transform_60a12b3c4d5e6f789`)

## Container Types

### 1. Structure Execution Containers (`_<structureName>`)
- Created when processing structured data
- Example: `_CustomerData`, `_OrderDetails`
- Contains records conforming to the structure schema

### 2. Process Execution Containers (`_process_<id>`)
- Created for overall process execution
- Tracks execution state and metadata
- Example: `_process_5eb450ec9718c439444f13bf`

### 3. Component-Specific Containers
- **Transform**: `_transform_<id>` - Results of transformations
- **Filter**: `_filter_<id>` - Filtered data subsets
- **Sort**: `_sort_<id>` - Sorted data with indexes
- **Join**: `_join_<id>` - Results of join operations
- **Clustering**: `_cluster_<id>` - Grouped/aggregated data
- **Split**: `_split_<id>` - Split data results

### 4. Temporary Containers (`_temp_<id>`)
- Used for intermediate processing
- Automatically cleaned up after execution

## Key Properties

### Package ID (`_packageId`)
- Unique identifier for execution instance
- Links all containers from same execution
- Used for tracking and debugging

### Indexes
- Sort containers create indexes: `SORT_<id>`
- Format: `{ field1: 1, field2: -1, _packageId: 1 }`
- Improves query performance

## Lifecycle

1. **Creation**: Container created at component execution start
2. **Population**: Data loaded/generated into container
3. **Processing**: Data transformed/filtered/manipulated
4. **Consumption**: Other components read the data
5. **Persistence**: Some containers persist for debugging
6. **Cleanup**: Temporary containers deleted after execution

## Usage Patterns

### Pipeline Pattern
```
_LoadedData -> _TransformedData -> _FilteredData -> _FinalOutput
```

### Fork-Join Pattern
```
_MainData -> (_Branch1, _Branch2) -> _JoinedResult
```

### Stage Pattern
```
_RawData -> _CleanedData -> _ValidatedData -> _EnrichedData
```

## MongoDB Operations

### Creating Container
```javascript
db.createCollection("_CustomerData")
```

### Adding Package ID Index
```javascript
db._CustomerData.createIndex({ _packageId: 1 })
```

### Querying Execution Data
```javascript
db._CustomerData.find({ _packageId: "exec_12345" })
```

## Best Practices

1. Always include `_packageId` for execution tracking
2. Create appropriate indexes for sort/filter operations
3. Clean up temporary containers after execution
4. Use meaningful structure names for containers
5. Monitor container sizes for performance

"""
        
        doc_path = '/Users/javiergimeno/entornos/CodeSemio_v2/EXECUTION_CONTAINERS.md'
        with open(doc_path, 'w') as f:
            f.write(doc)
        
        logger.info(f"Documentation saved to: {doc_path}")
        return doc_path


def main():
    """Add execution container semantics to OWL"""
    print("🔀 ADDING EXECUTION CONTAINER SEMANTICS")
    print("="*60)
    
    # Paths
    input_path = "/Users/javiergimeno/entornos/CodeSemio_v2/rosetta_etl_with_containers.owl"
    output_path = "/Users/javiergimeno/entornos/CodeSemio_v2/rosetta_etl_complete_final.owl"
    
    # Check input exists
    if not Path(input_path).exists():
        print(f"❌ Input ontology not found: {input_path}")
        return
    
    # Create enhancer
    enhancer = ExecutionContainerEnhancer(input_path)
    
    # Enhance ontology
    final_count = enhancer.enhance_ontology()
    
    # Save enhanced ontology
    enhancer.save(output_path)
    
    # Generate documentation
    doc_path = enhancer.generate_documentation()
    
    print(f"\n✅ Final ontology saved to: {output_path}")
    print(f"   Total triples: {final_count}")
    print(f"\n📄 Documentation saved to: {doc_path}")


if __name__ == "__main__":
    main()