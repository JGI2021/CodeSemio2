#!/usr/bin/env python3
"""
Enhanced OWL Ontology Generator for Rosetta ETL
Integrates all knowledge: original ontology + database schema + documentation
"""

import logging
import json
from datetime import datetime
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, URIRef
from rdflib.namespace import XSD
from typing import Dict, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EnhancedOntologyGenerator:
    """
    Generates an enhanced OWL ontology integrating all Rosetta knowledge
    """
    
    def __init__(self, semantic_knowledge_path: str = None):
        self.graph = Graph()
        
        # Load semantic knowledge from CodeBERT analysis
        self.semantic_knowledge = {}
        if semantic_knowledge_path and Path(semantic_knowledge_path).exists():
            with open(semantic_knowledge_path, 'r') as f:
                self.semantic_knowledge = json.load(f)
            logger.info(f"Loaded semantic knowledge: {len(self.semantic_knowledge.get('discovered_patterns', {}))} patterns")
        
        # Define namespaces
        self.ROSETTA = Namespace("http://codesemio.com/ontology/rosetta-etl-enhanced#")
        self.DB = Namespace("http://codesemio.com/ontology/rosetta-database#")
        self.PROC = Namespace("http://codesemio.com/ontology/rosetta-process#")
        
        # Bind prefixes
        self.graph.bind("rosetta", self.ROSETTA)
        self.graph.bind("db", self.DB)
        self.graph.bind("proc", self.PROC)
        self.graph.bind("owl", OWL)
        self.graph.bind("rdfs", RDFS)
        
        # Define ontology
        self.ontology = URIRef("http://codesemio.com/ontology/rosetta-etl-enhanced")
        self.graph.add((self.ontology, RDF.type, OWL.Ontology))
        self.graph.add((self.ontology, RDFS.label, Literal("Rosetta ETL Enhanced Ontology")))
        self.graph.add((self.ontology, RDFS.comment, Literal("Complete ontology integrating code, database, and documentation knowledge")))
        
    def create_database_classes(self):
        """Create classes for MongoDB collections"""
        logger.info("Creating database collection classes...")
        
        # Define MongoDB Collection as top class
        mongo_collection = self.DB.MongoDBCollection
        self.graph.add((mongo_collection, RDF.type, OWL.Class))
        self.graph.add((mongo_collection, RDFS.label, Literal("MongoDB Collection")))
        
        # Core collections
        collections = {
            'DataProcesses': {
                'description': 'ETL processes defined in Rosetta',
                'properties': ['name', 'owner', 'diagram', 'workSpace', 'creation'],
                'category': 'core'
            },
            'DataFunctions': {
                'description': 'Data loading and generation functions',
                'properties': ['name', 'structure', 'type', 'datalogic', 'formats'],
                'category': 'core'
            },
            'Transformations': {
                'description': 'Transformations between structures with business logic',
                'properties': ['origin', 'end', 'fields', 'diagram', 'state'],
                'category': 'core'
            },
            'Structures': {
                'description': 'Data field definitions and schemas',
                'properties': ['name', 'fields', 'container', 'transcodification'],
                'category': 'core'
            },
            'Filters': {
                'description': 'Data filtering operations',
                'properties': ['name', 'structure', 'diagram', 'state'],
                'category': 'operation'
            },
            'Sorts': {
                'description': 'Data sorting operations',
                'properties': ['name', 'structure', 'fields'],
                'category': 'operation'
            },
            'Joins': {
                'description': 'Data joining operations',
                'properties': ['name', 'leftStructure', 'rightStructure', 'joinCondition'],
                'category': 'operation'
            },
            'Splits': {
                'description': 'Data splitting operations',
                'properties': ['name', 'structure', 'splitCondition'],
                'category': 'operation'
            },
            'Clusterings': {
                'description': 'Data grouping operations',
                'properties': ['name', 'structure', 'groupByFields'],
                'category': 'operation'
            },
            'Planifications': {
                'description': 'Scheduled process executions',
                'properties': ['name', 'dataProcess', 'schedule', 'active'],
                'category': 'execution'
            },
            'ProcessExecs': {
                'description': 'Process execution records',
                'properties': ['dataProcess', 'status', 'startTime', 'endTime'],
                'category': 'execution'
            },
            'ProcessNodeExecs': {
                'description': 'Individual node execution records',
                'properties': ['processExec', 'node', 'status', 'duration'],
                'category': 'execution'
            }
        }
        
        for coll_name, coll_info in collections.items():
            coll_uri = self.DB[coll_name]
            self.graph.add((coll_uri, RDF.type, OWL.Class))
            self.graph.add((coll_uri, RDFS.subClassOf, mongo_collection))
            self.graph.add((coll_uri, RDFS.label, Literal(coll_name)))
            self.graph.add((coll_uri, RDFS.comment, Literal(coll_info['description'])))
            
            # Add category
            self.graph.add((coll_uri, self.DB.category, Literal(coll_info['category'])))
            
            # Add properties
            for prop in coll_info['properties']:
                prop_uri = self.DB[f"has{prop.capitalize()}"]
                self.graph.add((prop_uri, RDF.type, OWL.DatatypeProperty))
                self.graph.add((prop_uri, RDFS.domain, coll_uri))
                self.graph.add((prop_uri, RDFS.range, XSD.string))
    
    def create_process_classes(self):
        """Create classes for ETL process components"""
        logger.info("Creating process component classes...")
        
        # Define Process Component as top class
        process_component = self.PROC.ProcessComponent
        self.graph.add((process_component, RDF.type, OWL.Class))
        self.graph.add((process_component, RDFS.label, Literal("Process Component")))
        
        # Component types
        components = {
            'LoadComponent': {
                'description': 'Data loading component',
                'maps_to': 'DataFunctions',
                'async': False
            },
            'GenerationComponent': {
                'description': 'Data generation component',
                'maps_to': 'DataFunctions',
                'async': False
            },
            'TransformationComponent': {
                'description': 'Data transformation component',
                'maps_to': 'Transformations',
                'async': True
            },
            'FilterComponent': {
                'description': 'Data filtering component',
                'maps_to': 'Filters',
                'async': False
            },
            'SortComponent': {
                'description': 'Data sorting component',
                'maps_to': 'Sorts',
                'async': False
            },
            'JoinComponent': {
                'description': 'Data joining component',
                'maps_to': 'Joins',
                'async': False
            },
            'SplitComponent': {
                'description': 'Data splitting component',
                'maps_to': 'Splits',
                'async': False
            },
            'ClusteringComponent': {
                'description': 'Data clustering component',
                'maps_to': 'Clusterings',
                'async': False
            }
        }
        
        for comp_name, comp_info in components.items():
            comp_uri = self.PROC[comp_name]
            self.graph.add((comp_uri, RDF.type, OWL.Class))
            self.graph.add((comp_uri, RDFS.subClassOf, process_component))
            self.graph.add((comp_uri, RDFS.label, Literal(comp_name)))
            self.graph.add((comp_uri, RDFS.comment, Literal(comp_info['description'])))
            
            # Add mapping to database collection
            maps_to = self.DB[comp_info['maps_to']]
            self.graph.add((comp_uri, self.PROC.mapsToCollection, maps_to))
            
            # Add async property
            self.graph.add((comp_uri, self.PROC.isAsync, Literal(comp_info['async'])))
    
    def create_relationships(self):
        """Create object properties representing relationships"""
        logger.info("Creating relationships...")
        
        # Process flow relationships
        has_input = self.PROC.hasInput
        self.graph.add((has_input, RDF.type, OWL.ObjectProperty))
        self.graph.add((has_input, RDFS.label, Literal("has input")))
        self.graph.add((has_input, RDFS.domain, self.PROC.ProcessComponent))
        self.graph.add((has_input, RDFS.range, self.PROC.ProcessComponent))
        
        has_output = self.PROC.hasOutput
        self.graph.add((has_output, RDF.type, OWL.ObjectProperty))
        self.graph.add((has_output, RDFS.label, Literal("has output")))
        self.graph.add((has_output, RDFS.domain, self.PROC.ProcessComponent))
        self.graph.add((has_output, RDFS.range, self.PROC.ProcessComponent))
        
        # Database relationships
        belongs_to_workspace = self.DB.belongsToWorkspace
        self.graph.add((belongs_to_workspace, RDF.type, OWL.ObjectProperty))
        self.graph.add((belongs_to_workspace, RDFS.label, Literal("belongs to workspace")))
        self.graph.add((belongs_to_workspace, RDFS.domain, self.DB.DataProcesses))
        self.graph.add((belongs_to_workspace, RDFS.range, self.DB.Workspaces))
        
        uses_structure = self.DB.usesStructure
        self.graph.add((uses_structure, RDF.type, OWL.ObjectProperty))
        self.graph.add((uses_structure, RDFS.label, Literal("uses structure")))
        self.graph.add((uses_structure, RDFS.domain, self.DB.DataFunctions))
        self.graph.add((uses_structure, RDFS.range, self.DB.Structures))
        
        transforms_from = self.DB.transformsFrom
        self.graph.add((transforms_from, RDF.type, OWL.ObjectProperty))
        self.graph.add((transforms_from, RDFS.label, Literal("transforms from")))
        self.graph.add((transforms_from, RDFS.domain, self.DB.Transformations))
        self.graph.add((transforms_from, RDFS.range, self.DB.Structures))
        
        transforms_to = self.DB.transformsTo
        self.graph.add((transforms_to, RDF.type, OWL.ObjectProperty))
        self.graph.add((transforms_to, RDFS.label, Literal("transforms to")))
        self.graph.add((transforms_to, RDFS.domain, self.DB.Transformations))
        self.graph.add((transforms_to, RDFS.range, self.DB.Structures))
    
    def add_business_rules(self):
        """Add business rules as axioms"""
        logger.info("Adding business rules...")
        
        # Rule class
        business_rule = self.ROSETTA.BusinessRule
        self.graph.add((business_rule, RDF.type, OWL.Class))
        self.graph.add((business_rule, RDFS.label, Literal("Business Rule")))
        
        rules = [
            {
                'uri': 'ETLFlowRule',
                'description': 'ETL flow follows: dataprocesses → operations → transformations → structures',
                'type': 'flow_rule'
            },
            {
                'uri': 'ExecutionHierarchyRule',
                'description': 'Execution hierarchy: planifications → processexecs → processnodeexecs',
                'type': 'execution_rule'
            },
            {
                'uri': 'UniqueIdRule',
                'description': 'Every collection document must have unique _id',
                'type': 'integrity_rule'
            },
            {
                'uri': 'AsyncTransformationRule',
                'description': 'TransformationComponent operations execute asynchronously',
                'type': 'performance_rule'
            },
            {
                'uri': 'NodeConnectionRule',
                'description': 'Process flow determined by inputs/outputs connections between nodes',
                'type': 'navigation_rule'
            },
            {
                'uri': 'WorkspaceIsolationRule',
                'description': 'Workspaces isolate ETL elements by context',
                'type': 'governance_rule'
            }
        ]
        
        for rule in rules:
            rule_uri = self.ROSETTA[rule['uri']]
            self.graph.add((rule_uri, RDF.type, business_rule))
            self.graph.add((rule_uri, RDFS.label, Literal(rule['uri'])))
            self.graph.add((rule_uri, RDFS.comment, Literal(rule['description'])))
            self.graph.add((rule_uri, self.ROSETTA.ruleType, Literal(rule['type'])))
    
    def add_etl_patterns(self):
        """Add ETL patterns"""
        logger.info("Adding ETL patterns...")
        
        # Pattern class
        etl_pattern = self.ROSETTA.ETLPattern
        self.graph.add((etl_pattern, RDF.type, OWL.Class))
        self.graph.add((etl_pattern, RDFS.label, Literal("ETL Pattern")))
        
        patterns = [
            {
                'name': 'ExtractPattern',
                'components': ['LoadComponent', 'GenerationComponent'],
                'collections': ['DataFunctions', 'DatabaseConnections', 'Folders']
            },
            {
                'name': 'TransformPattern',
                'components': ['TransformationComponent'],
                'collections': ['Transformations', 'Structures', 'Functions']
            },
            {
                'name': 'LoadPattern',
                'components': ['LoadComponent'],
                'collections': ['DataGenerations', 'DataLoads']
            },
            {
                'name': 'OrchestrationPattern',
                'components': ['All'],
                'collections': ['DataProcesses', 'Planifications']
            },
            {
                'name': 'MonitoringPattern',
                'components': ['All'],
                'collections': ['ProcessExecs', 'ProcessNodeExecs']
            }
        ]
        
        for pattern in patterns:
            pattern_uri = self.ROSETTA[pattern['name']]
            self.graph.add((pattern_uri, RDF.type, etl_pattern))
            self.graph.add((pattern_uri, RDFS.label, Literal(pattern['name'])))
            
            # Link components
            for comp in pattern['components']:
                if comp != 'All':
                    comp_uri = self.PROC[comp]
                    self.graph.add((pattern_uri, self.ROSETTA.usesComponent, comp_uri))
            
            # Link collections
            for coll in pattern['collections']:
                coll_uri = self.DB[coll]
                self.graph.add((pattern_uri, self.ROSETTA.usesCollection, coll_uri))
    
    def add_functions_from_original(self):
        """Import functions from original ontology"""
        logger.info("Adding functions from original ontology...")
        
        # Key functions to preserve
        functions = [
            'saveTransformationOnClick',
            'processTranscodification', 
            'downloadData',
            'editTransformation',
            'getDataFunctionData',
            'saveProcessOnClick',
            'saveFilterOnClick',
            'processDiagram',
            'getTransformationInfo',
            'getFilters'
        ]
        
        for func_name in functions:
            func_uri = self.ROSETTA[func_name]
            self.graph.add((func_uri, RDF.type, self.ROSETTA.Function))
            self.graph.add((func_uri, RDFS.label, Literal(func_name)))
            
            # Add complexity for known complex functions
            if func_name in ['processTranscodification', 'downloadData', 'processDiagram']:
                self.graph.add((func_uri, self.ROSETTA.hasComplexity, Literal('complex')))
            
            # Add async property for known async functions
            if func_name in ['saveTransformationOnClick', 'downloadData', 'editTransformation']:
                self.graph.add((func_uri, self.ROSETTA.isAsync, Literal(True)))
    
    def add_discovered_patterns(self):
        """Add patterns discovered by CodeBERT analysis"""
        if not self.semantic_knowledge:
            return
            
        logger.info("Adding discovered semantic patterns...")
        
        # Create pattern instances
        patterns = self.semantic_knowledge.get('discovered_patterns', {})
        
        for pattern_name, count in patterns.items():
            pattern_uri = self.ROSETTA[f"Pattern_{pattern_name}"]
            self.graph.add((pattern_uri, RDF.type, self.ROSETTA.SemanticPattern))
            self.graph.add((pattern_uri, RDFS.label, Literal(pattern_name)))
            self.graph.add((pattern_uri, self.ROSETTA.occurrences, Literal(count)))
            
            # Add pattern category
            if 'ASYNC' in pattern_name:
                self.graph.add((pattern_uri, self.ROSETTA.patternCategory, Literal('async')))
            elif 'MONGODB' in pattern_name:
                self.graph.add((pattern_uri, self.ROSETTA.patternCategory, Literal('database')))
            elif 'ETL' in pattern_name or 'EXTRACT' in pattern_name or 'TRANSFORM' in pattern_name or 'LOAD' in pattern_name:
                self.graph.add((pattern_uri, self.ROSETTA.patternCategory, Literal('etl')))
            else:
                self.graph.add((pattern_uri, self.ROSETTA.patternCategory, Literal('dataflow')))
    
    def add_complexity_metrics(self):
        """Add complexity metrics from analysis"""
        if not self.semantic_knowledge:
            return
            
        logger.info("Adding complexity metrics...")
        
        complexity = self.semantic_knowledge.get('complexity_analysis', {})
        
        # Create complexity class
        complexity_class = self.ROSETTA.ComplexityIndicator
        self.graph.add((complexity_class, RDF.type, OWL.Class))
        self.graph.add((complexity_class, RDFS.label, Literal("Complexity Indicator")))
        
        for indicator, count in complexity.items():
            indicator_uri = self.ROSETTA[indicator]
            self.graph.add((indicator_uri, RDF.type, complexity_class))
            self.graph.add((indicator_uri, RDFS.label, Literal(indicator.replace('_', ' ').title())))
            self.graph.add((indicator_uri, self.ROSETTA.occurrences, Literal(count)))
            
            # Add severity
            if 'HIGH' in indicator:
                self.graph.add((indicator_uri, self.ROSETTA.severity, Literal('high')))
            elif 'DEEP' in indicator or 'MANY' in indicator:
                self.graph.add((indicator_uri, self.ROSETTA.severity, Literal('medium')))
            else:
                self.graph.add((indicator_uri, self.ROSETTA.severity, Literal('low')))
    
    def add_semantic_domain_concepts(self):
        """Add domain concepts discovered by semantic analysis"""
        if not self.semantic_knowledge:
            return
            
        logger.info("Adding semantic domain concepts...")
        
        concepts = self.semantic_knowledge.get('domain_concepts', {})
        
        # Create domain concept class
        concept_class = self.ROSETTA.DomainConcept
        self.graph.add((concept_class, RDF.type, OWL.Class))
        self.graph.add((concept_class, RDFS.label, Literal("Domain Concept")))
        
        for concept_name, concept_data in concepts.items():
            concept_uri = self.ROSETTA[f"Concept_{concept_name}"]
            self.graph.add((concept_uri, RDF.type, concept_class))
            self.graph.add((concept_uri, RDFS.label, Literal(concept_name.title())))
            self.graph.add((concept_uri, self.ROSETTA.confidence, Literal(concept_data['average_confidence'])))
            self.graph.add((concept_uri, self.ROSETTA.occurrences, Literal(concept_data['occurrences'])))
            
            # Link to database collections if applicable
            if concept_name in ['filter', 'transformation', 'structure', 'clustering', 'workspace', 'planification']:
                collection_name = concept_name.capitalize() + 's'
                if hasattr(self.DB, collection_name):
                    self.graph.add((concept_uri, self.ROSETTA.mapsToCollection, self.DB[collection_name]))
    
    def add_semantic_business_rules(self):
        """Add business rules discovered by semantic analysis"""
        if not self.semantic_knowledge:
            return
            
        logger.info("Adding semantic business rules...")
        
        rules = self.semantic_knowledge.get('business_rules', [])
        
        for i, rule_data in enumerate(rules):
            rule_uri = self.ROSETTA[f"SemanticRule_{i}"]
            self.graph.add((rule_uri, RDF.type, self.ROSETTA.BusinessRule))
            self.graph.add((rule_uri, RDFS.label, Literal(rule_data['rule'])))
            self.graph.add((rule_uri, self.ROSETTA.confidence, Literal(rule_data['confidence'])))
            self.graph.add((rule_uri, self.ROSETTA.evidence, Literal(rule_data['evidence'])))
            self.graph.add((rule_uri, self.ROSETTA.source, Literal("CodeBERT_Analysis")))
    
    def generate_ontology(self, output_path: str):
        """Generate and save the enhanced ontology"""
        logger.info("Generating enhanced ontology...")
        
        # Create all components
        self.create_database_classes()
        self.create_process_classes()
        self.create_relationships()
        self.add_business_rules()
        self.add_etl_patterns()
        self.add_functions_from_original()
        
        # Add all semantic knowledge
        self.add_discovered_patterns()
        self.add_complexity_metrics()
        self.add_semantic_domain_concepts()
        self.add_semantic_business_rules()
        
        # Add metadata
        self.graph.add((self.ontology, self.ROSETTA.version, Literal("2.0")))
        self.graph.add((self.ontology, self.ROSETTA.createdDate, Literal(datetime.now().isoformat())))
        self.graph.add((self.ontology, self.ROSETTA.totalTriples, Literal(len(self.graph))))
        
        # Save ontology
        self.graph.serialize(destination=output_path, format='xml')
        logger.info(f"✅ Enhanced ontology saved to {output_path}")
        
        # Statistics
        stats = {
            'total_triples': len(self.graph),
            'classes': len(list(self.graph.subjects(RDF.type, OWL.Class))),
            'object_properties': len(list(self.graph.subjects(RDF.type, OWL.ObjectProperty))),
            'datatype_properties': len(list(self.graph.subjects(RDF.type, OWL.DatatypeProperty))),
            'individuals': len([s for s, p, o in self.graph if p == RDF.type and o != OWL.Class and o != OWL.ObjectProperty and o != OWL.DatatypeProperty])
        }
        
        return stats


def main():
    """Generate the enhanced ontology"""
    # Load semantic knowledge from CodeBERT analysis
    semantic_knowledge_path = '/Users/javiergimeno/entornos/CodeSemio_v2/phase2_semantic/semantic_knowledge.json'
    
    generator = EnhancedOntologyGenerator(semantic_knowledge_path)
    
    output_path = '/Users/javiergimeno/entornos/CodeSemio_v2/rosetta_etl_enhanced_complete_v2.owl'
    
    stats = generator.generate_ontology(output_path)
    
    print("\n📊 Enhanced Ontology Statistics:")
    print(f"  Total triples: {stats['total_triples']}")
    print(f"  Classes: {stats['classes']}")
    print(f"  Object properties: {stats['object_properties']}")
    print(f"  Datatype properties: {stats['datatype_properties']}")
    print(f"  Individuals: {stats['individuals']}")
    
    print(f"\n✅ Enhanced ontology created: {output_path}")


if __name__ == "__main__":
    main()