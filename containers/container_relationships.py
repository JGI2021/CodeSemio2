#!/usr/bin/env python3
"""
Add Container Semantics to OWL Ontology and RAG System
Based on Notion documentation about MongoDB container relationships
"""

import logging
import json
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, URIRef
from rdflib.namespace import XSD
from typing import Dict, List
import numpy as np
from sentence_transformers import SentenceTransformer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ContainerSemanticsEnhancer:
    """Add container relationships and semantics to ontology and RAG"""
    
    def __init__(self, owl_path: str):
        # Load existing ontology
        logger.info(f"Loading ontology from: {owl_path}")
        self.graph = Graph()
        self.graph.parse(owl_path, format="xml")
        
        # Define namespaces
        self.ROSETTA = Namespace("http://codesemio.com/ontology/rosetta-etl#")
        self.CONTAINER = Namespace("http://codesemio.com/ontology/container#")
        self.REL = Namespace("http://codesemio.com/ontology/relationship#")
        
        # Bind prefixes
        self.graph.bind("rosetta", self.ROSETTA)
        self.graph.bind("container", self.CONTAINER)
        self.graph.bind("rel", self.REL)
        self.graph.bind("owl", OWL)
        self.graph.bind("rdfs", RDFS)
        
        # Initialize embeddings model for RAG
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        
    def add_container_classes(self):
        """Add container-specific classes to ontology"""
        logger.info("Adding container classes...")
        
        # Main Container class
        container_class = self.CONTAINER.Container
        self.graph.add((container_class, RDF.type, OWL.Class))
        self.graph.add((container_class, RDFS.label, Literal("Container")))
        self.graph.add((container_class, RDFS.comment, 
                       Literal("Base class for all container types in Rosetta ETL")))
        
        # Container types
        container_types = {
            'WorkspaceContainer': 'Container that holds all process elements for a workspace',
            'ProcessContainer': 'DataProcess container holding diagram nodes',
            'NodeContainer': 'Individual node within a process diagram',
            'CollectionContainer': 'MongoDB collection acting as a container',
            'ExecutionContainer': 'Container for process execution records'
        }
        
        added = 3  # Base Container class
        for container_type, description in container_types.items():
            uri = self.CONTAINER[container_type]
            self.graph.add((uri, RDF.type, OWL.Class))
            self.graph.add((uri, RDFS.subClassOf, container_class))
            self.graph.add((uri, RDFS.label, Literal(container_type)))
            self.graph.add((uri, RDFS.comment, Literal(description)))
            added += 4
        
        logger.info(f"Added {added} container class triples")
        return added
    
    def add_container_relationships(self):
        """Add container relationship properties"""
        logger.info("Adding container relationships...")
        
        # Container relationships from Notion documentation
        relationships = {
            'contains': {
                'domain': self.CONTAINER.WorkspaceContainer,
                'range': self.ROSETTA.DataProcess,
                'description': 'Workspace contains DataProcesses'
            },
            'belongsTo': {
                'domain': self.ROSETTA.DataProcess,
                'range': self.CONTAINER.WorkspaceContainer,
                'description': 'Process belongs to a Workspace'
            },
            'hasOwner': {
                'domain': self.ROSETTA.DataProcess,
                'range': self.ROSETTA.Company,
                'description': 'Process has a Company owner'
            },
            'hasDiagram': {
                'domain': self.ROSETTA.DataProcess,
                'range': self.CONTAINER.ProcessContainer,
                'description': 'Process has a diagram container with nodes'
            },
            'hasNode': {
                'domain': self.CONTAINER.ProcessContainer,
                'range': self.CONTAINER.NodeContainer,
                'description': 'Diagram contains nodes'
            },
            'referencesCollection': {
                'domain': self.CONTAINER.NodeContainer,
                'range': self.CONTAINER.CollectionContainer,
                'description': 'Node references data in MongoDB collection'
            },
            'hasInput': {
                'domain': self.CONTAINER.NodeContainer,
                'range': self.CONTAINER.NodeContainer,
                'description': 'Node has input connection from another node'
            },
            'hasOutput': {
                'domain': self.CONTAINER.NodeContainer,
                'range': self.CONTAINER.NodeContainer,
                'description': 'Node has output connection to another node'
            },
            'usesStructure': {
                'domain': self.CONTAINER.NodeContainer,
                'range': self.ROSETTA.Structure,
                'description': 'Node uses a data structure definition'
            },
            'tracksExecution': {
                'domain': self.CONTAINER.ExecutionContainer,
                'range': self.ROSETTA.DataProcess,
                'description': 'Execution container tracks process executions'
            }
        }
        
        added = 0
        for rel_name, rel_info in relationships.items():
            rel_uri = self.REL[rel_name]
            self.graph.add((rel_uri, RDF.type, OWL.ObjectProperty))
            self.graph.add((rel_uri, RDFS.label, Literal(rel_name)))
            self.graph.add((rel_uri, RDFS.comment, Literal(rel_info['description'])))
            self.graph.add((rel_uri, RDFS.domain, rel_info['domain']))
            self.graph.add((rel_uri, RDFS.range, rel_info['range']))
            added += 5
        
        logger.info(f"Added {added} relationship triples")
        return added
    
    def add_container_mappings(self):
        """Add specific container-to-collection mappings"""
        logger.info("Adding container-to-collection mappings...")
        
        # Node component to MongoDB collection mappings
        mappings = {
            'LoadComponentMapping': {
                'component': 'LoadComponent',
                'collection': 'datafunctions',
                'description': 'LoadComponent nodes reference datafunctions collection'
            },
            'GenerationComponentMapping': {
                'component': 'GenerationComponent', 
                'collection': 'datafunctions',
                'description': 'GenerationComponent nodes reference datafunctions collection'
            },
            'TransformationComponentMapping': {
                'component': 'TransformationComponent',
                'collection': 'transformations',
                'description': 'TransformationComponent nodes reference transformations collection'
            },
            'FilterComponentMapping': {
                'component': 'FilterComponent',
                'collection': 'filters',
                'description': 'FilterComponent nodes reference filters collection'
            },
            'SortComponentMapping': {
                'component': 'SortComponent',
                'collection': 'sorts',
                'description': 'SortComponent nodes reference sorts collection'
            },
            'ClusteringComponentMapping': {
                'component': 'ClusteringComponent',
                'collection': 'clusterings',
                'description': 'ClusteringComponent nodes reference clusterings collection'
            },
            'JoinComponentMapping': {
                'component': 'JoinComponent',
                'collection': 'joins',
                'description': 'JoinComponent nodes reference joins collection'
            },
            'SplitComponentMapping': {
                'component': 'SplitComponent',
                'collection': 'splits',
                'description': 'SplitComponent nodes reference splits collection'
            }
        }
        
        # Create ContainerMapping class
        mapping_class = self.CONTAINER.ContainerMapping
        self.graph.add((mapping_class, RDF.type, OWL.Class))
        self.graph.add((mapping_class, RDFS.label, Literal("Container Mapping")))
        self.graph.add((mapping_class, RDFS.comment, 
                       Literal("Mapping between node components and MongoDB collections")))
        
        added = 3
        for mapping_name, mapping_info in mappings.items():
            mapping_uri = self.CONTAINER[mapping_name]
            self.graph.add((mapping_uri, RDF.type, mapping_class))
            self.graph.add((mapping_uri, RDFS.label, Literal(mapping_name)))
            self.graph.add((mapping_uri, RDFS.comment, Literal(mapping_info['description'])))
            self.graph.add((mapping_uri, self.CONTAINER.mapsComponent, 
                           Literal(mapping_info['component'])))
            self.graph.add((mapping_uri, self.CONTAINER.toCollection, 
                           Literal(mapping_info['collection'])))
            added += 5
        
        logger.info(f"Added {added} mapping triples")
        return added
    
    def add_container_flow_semantics(self):
        """Add process flow semantics"""
        logger.info("Adding container flow semantics...")
        
        # Process flow class
        flow_class = self.CONTAINER.ProcessFlow
        self.graph.add((flow_class, RDF.type, OWL.Class))
        self.graph.add((flow_class, RDFS.label, Literal("Process Flow")))
        self.graph.add((flow_class, RDFS.comment, 
                       Literal("Represents the flow of data through process nodes")))
        
        # Flow properties
        flow_properties = {
            'startsFrom': 'Flow starts from LoadComponent (empty inputs)',
            'flowsThrough': 'Data flows through transformation nodes',
            'connectsVia': 'Nodes connect via outputs.connections',
            'endsAt': 'Flow ends at final output node',
            'executionOrder': 'Determined by input/output connections'
        }
        
        added = 3
        for prop_name, description in flow_properties.items():
            prop_uri = self.CONTAINER[prop_name]
            self.graph.add((prop_uri, RDF.type, OWL.DatatypeProperty))
            self.graph.add((prop_uri, RDFS.label, Literal(prop_name)))
            self.graph.add((prop_uri, RDFS.comment, Literal(description)))
            self.graph.add((prop_uri, RDFS.domain, flow_class))
            added += 4
        
        logger.info(f"Added {added} flow semantic triples")
        return added
    
    def generate_rag_embeddings(self):
        """Generate embeddings for container semantics for RAG system"""
        logger.info("Generating RAG embeddings for container semantics...")
        
        # Container semantic documents
        container_docs = [
            # Container structure
            {
                'id': 'container_hierarchy',
                'text': """
                Rosetta ETL Container Hierarchy:
                The system uses a hierarchical container structure where Workspaces contain DataProcesses.
                Each DataProcess contains a diagram with nodes. Nodes are containers that reference
                specific MongoDB collections based on their component type.
                Top level: Workspaces and Companies
                Process level: DataProcesses with diagrams
                Node level: Individual components (Load, Transform, Filter, etc.)
                Execution level: ProcessExecs and ProcessNodeExecs track execution
                """,
                'metadata': {'type': 'container_structure', 'source': 'notion_docs'}
            },
            
            # Component mappings
            {
                'id': 'component_mappings',
                'text': """
                Component to Collection Mappings:
                LoadComponent and GenerationComponent -> datafunctions collection
                TransformationComponent -> transformations collection
                FilterComponent -> filters collection
                SortComponent -> sorts collection
                ClusteringComponent -> clusterings collection
                JoinComponent -> joins collection
                SplitComponent -> splits collection
                Each node's data.id references the ObjectId in the corresponding collection
                """,
                'metadata': {'type': 'component_mapping', 'source': 'notion_docs'}
            },
            
            # Process flow
            {
                'id': 'process_flow',
                'text': """
                Process Flow Navigation:
                1. Start from DataProcess in dataprocesses collection
                2. Access diagram.nodes array for all process nodes
                3. Each node has: id, name (component type), data (reference), inputs, outputs
                4. LoadComponent has empty inputs (starting point)
                5. Follow outputs.structures.connections to find next nodes
                6. Node execution order determined by input/output connections
                7. Position field contains x,y coordinates for visual layout
                """,
                'metadata': {'type': 'process_flow', 'source': 'notion_docs'}
            },
            
            # Container relationships
            {
                'id': 'container_relationships',  
                'text': """
                Container Relationships in Rosetta:
                - Workspace contains multiple DataProcesses (workspace field)
                - Company owns DataProcesses (owner field)
                - DataProcess contains diagram with nodes array
                - Each node references a MongoDB collection via data.id
                - Nodes connect via inputs/outputs forming directed graph
                - Structures define field schemas used by components
                - ProcessExecs track process execution history
                - ProcessNodeExecs track individual node executions
                """,
                'metadata': {'type': 'relationships', 'source': 'notion_docs'}
            },
            
            # Execution containers
            {
                'id': 'execution_containers',
                'text': """
                Execution and Tracking Containers:
                Planifications: Scheduled process executions
                ProcessExecs: Records of process runs with timestamps and status
                ProcessNodeExecs: Detailed execution logs for each node
                These containers maintain execution history and enable monitoring
                Indexes: creation_01 for planifications, dataProcess_1_creation_-1 for execs
                """,
                'metadata': {'type': 'execution', 'source': 'notion_docs'}
            }
        ]
        
        # Generate embeddings
        embeddings_data = []
        for doc in container_docs:
            embedding = self.embedder.encode(doc['text'])
            embeddings_data.append({
                'id': doc['id'],
                'text': doc['text'],
                'embedding': embedding.tolist(),
                'metadata': doc['metadata']
            })
        
        # Save embeddings for RAG
        output_path = '/Users/javiergimeno/entornos/CodeSemio_v2/container_semantics_embeddings.json'
        with open(output_path, 'w') as f:
            json.dump(embeddings_data, f, indent=2)
        
        logger.info(f"Generated {len(embeddings_data)} embeddings for RAG")
        logger.info(f"Saved to: {output_path}")
        
        return len(embeddings_data)
    
    def enhance_ontology(self):
        """Add all container enhancements to ontology"""
        logger.info("Enhancing ontology with container semantics...")
        
        initial_count = len(self.graph)
        total_added = 0
        
        # Add all enhancements
        total_added += self.add_container_classes()
        total_added += self.add_container_relationships()
        total_added += self.add_container_mappings()
        total_added += self.add_container_flow_semantics()
        
        # Generate RAG embeddings
        num_embeddings = self.generate_rag_embeddings()
        
        final_count = len(self.graph)
        logger.info(f"Ontology enhanced: {initial_count} -> {final_count} triples (+{total_added})")
        logger.info(f"Generated {num_embeddings} RAG embeddings")
        
        return final_count, num_embeddings
    
    def save(self, output_path: str):
        """Save enhanced ontology"""
        logger.info(f"Saving enhanced ontology to: {output_path}")
        self.graph.serialize(destination=output_path, format='xml')
        logger.info(f"Saved {len(self.graph)} triples")


def main():
    """Add container semantics to OWL and RAG"""
    print("🔀 ADDING CONTAINER SEMANTICS")
    print("="*60)
    
    # Paths
    input_path = "/Users/javiergimeno/entornos/CodeSemio_v2/rosetta_etl_fixed_hierarchy.owl"
    output_path = "/Users/javiergimeno/entornos/CodeSemio_v2/rosetta_etl_with_containers.owl"
    
    # Check input exists
    if not Path(input_path).exists():
        print(f"❌ Input ontology not found: {input_path}")
        return
    
    # Create enhancer
    enhancer = ContainerSemanticsEnhancer(input_path)
    
    # Enhance ontology
    final_count, num_embeddings = enhancer.enhance_ontology()
    
    # Save enhanced ontology
    enhancer.save(output_path)
    
    print(f"\n✅ Enhanced ontology saved to: {output_path}")
    print(f"   Total triples: {final_count}")
    print(f"   RAG embeddings: {num_embeddings}")
    
    # Also create visualization
    print("\n📊 Generating container visualizations...")
    import subprocess
    subprocess.run(['python', 'visualize_containers.py'])


if __name__ == "__main__":
    main()