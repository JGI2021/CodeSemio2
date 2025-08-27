#!/usr/bin/env python3
"""
Merge OWL Ontologies
Preserves ALL content from original while adding semantic enhancements
"""

import logging
import json
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, URIRef
from rdflib.namespace import XSD
from typing import Dict, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OntologyMerger:
    """
    Merges original ontology with semantic knowledge, preserving all content
    """
    
    def __init__(self, original_owl_path: str, semantic_knowledge_path: str = None):
        # CRITICAL: Start by loading the ORIGINAL ontology, not creating a new one!
        logger.info(f"Loading original ontology from: {original_owl_path}")
        self.graph = Graph()
        self.graph.parse(original_owl_path, format="xml")
        
        # Count initial triples
        initial_count = len(self.graph)
        logger.info(f"Loaded {initial_count} triples from original ontology")
        
        # Load semantic knowledge from CodeBERT analysis
        self.semantic_knowledge = {}
        if semantic_knowledge_path and Path(semantic_knowledge_path).exists():
            with open(semantic_knowledge_path, 'r') as f:
                self.semantic_knowledge = json.load(f)
            logger.info(f"Loaded semantic knowledge: {len(self.semantic_knowledge.get('discovered_patterns', {}))} patterns")
        
        # Define namespaces (matching original)
        self.ROSETTA = Namespace("http://codesemio.com/ontology/rosetta-etl#")
        self.DB = Namespace("http://codesemio.com/ontology/rosetta-database#")
        self.PROC = Namespace("http://codesemio.com/ontology/rosetta-process#")
        self.SEMANTIC = Namespace("http://codesemio.com/ontology/semantic#")
        
        # Bind prefixes
        self.graph.bind("rosetta", self.ROSETTA)
        self.graph.bind("db", self.DB)
        self.graph.bind("proc", self.PROC)
        self.graph.bind("semantic", self.SEMANTIC)
        self.graph.bind("owl", OWL)
        self.graph.bind("rdfs", RDFS)
        
    def add_semantic_patterns(self):
        """Add discovered semantic patterns to existing ontology"""
        logger.info("Adding semantic patterns...")
        patterns = self.semantic_knowledge.get('discovered_patterns', {})
        
        # Create SemanticPattern class if not exists
        semantic_pattern_class = self.SEMANTIC.SemanticPattern
        self.graph.add((semantic_pattern_class, RDF.type, OWL.Class))
        self.graph.add((semantic_pattern_class, RDFS.label, Literal("Semantic Pattern")))
        self.graph.add((semantic_pattern_class, RDFS.comment, 
                       Literal("Patterns discovered through semantic analysis")))
        
        added = 0
        for pattern_name, count in patterns.items():
            pattern_uri = self.SEMANTIC[f"Pattern_{pattern_name}"]
            self.graph.add((pattern_uri, RDF.type, semantic_pattern_class))
            self.graph.add((pattern_uri, RDFS.label, Literal(pattern_name)))
            self.graph.add((pattern_uri, self.SEMANTIC.occurrences, Literal(count, datatype=XSD.integer)))
            added += 3
        
        logger.info(f"Added {added} triples for {len(patterns)} semantic patterns")
        return added
    
    def add_complexity_metrics(self):
        """Add code complexity metrics"""
        logger.info("Adding complexity metrics...")
        complexity = self.semantic_knowledge.get('complexity_analysis', {})
        
        # Create ComplexityMetric class
        complexity_class = self.SEMANTIC.ComplexityMetric
        self.graph.add((complexity_class, RDF.type, OWL.Class))
        self.graph.add((complexity_class, RDFS.label, Literal("Complexity Metric")))
        
        added = 2
        for metric_type, files in complexity.items():
            if isinstance(files, dict):
                for file_name, value in files.items():
                    metric_uri = self.SEMANTIC[f"Metric_{metric_type}_{file_name.replace('/', '_')}"]
                    self.graph.add((metric_uri, RDF.type, complexity_class))
                    self.graph.add((metric_uri, RDFS.label, Literal(f"{metric_type}: {file_name}")))
                    self.graph.add((metric_uri, self.SEMANTIC.value, Literal(value, datatype=XSD.float)))
                    added += 3
        
        logger.info(f"Added {added} triples for complexity metrics")
        return added
    
    def add_domain_concepts(self):
        """Add domain concepts discovered"""
        logger.info("Adding domain concepts...")
        concepts = self.semantic_knowledge.get('domain_concepts', {})
        
        # Create DomainConcept class
        domain_class = self.SEMANTIC.DomainConcept
        self.graph.add((domain_class, RDF.type, OWL.Class))
        self.graph.add((domain_class, RDFS.label, Literal("Domain Concept")))
        
        added = 2
        for concept, count in concepts.items():
            concept_uri = self.SEMANTIC[f"Concept_{concept}"]
            self.graph.add((concept_uri, RDF.type, domain_class))
            self.graph.add((concept_uri, RDFS.label, Literal(concept)))
            self.graph.add((concept_uri, self.SEMANTIC.frequency, Literal(count, datatype=XSD.integer)))
            added += 3
        
        logger.info(f"Added {added} triples for {len(concepts)} domain concepts")
        return added
    
    def add_business_rules(self):
        """Add business rules discovered"""
        logger.info("Adding business rules...")
        rules = self.semantic_knowledge.get('business_rules', [])
        
        # Create BusinessRule class
        rule_class = self.SEMANTIC.BusinessRule
        self.graph.add((rule_class, RDF.type, OWL.Class))
        self.graph.add((rule_class, RDFS.label, Literal("Business Rule")))
        
        added = 2
        for i, rule_desc in enumerate(rules):
            if isinstance(rule_desc, str):
                rule_uri = self.SEMANTIC[f"Rule_{i+1}"]
                self.graph.add((rule_uri, RDF.type, rule_class))
                self.graph.add((rule_uri, RDFS.label, Literal(f"Rule {i+1}")))
                self.graph.add((rule_uri, RDFS.comment, Literal(rule_desc)))
                added += 3
        
        logger.info(f"Added {added} triples for {len(rules)} business rules")
        return added
    
    def add_documentation_knowledge(self):
        """Add knowledge from Notion documentation"""
        logger.info("Adding documentation knowledge...")
        
        # Create DocumentationInsight class
        doc_class = self.SEMANTIC.DocumentationInsight
        self.graph.add((doc_class, RDF.type, OWL.Class))
        self.graph.add((doc_class, RDFS.label, Literal("Documentation Insight")))
        
        added = 2
        
        # Add key insights from Notion docs
        insights = [
            "DataProcesses store ETL workflow definitions",
            "DataFunctions handle data loading and generation",
            "Transformations contain business logic mapping",
            "Structures define data schemas and fields",
            "Filters apply conditional data selection",
            "Process execution follows directed graph pattern",
            "MongoDB collections use flexible schema design"
        ]
        
        for i, insight in enumerate(insights):
            insight_uri = self.SEMANTIC[f"DocInsight_{i+1}"]
            self.graph.add((insight_uri, RDF.type, doc_class))
            self.graph.add((insight_uri, RDFS.label, Literal(f"Insight {i+1}")))
            self.graph.add((insight_uri, RDFS.comment, Literal(insight)))
            added += 3
        
        logger.info(f"Added {added} triples for documentation insights")
        return added
    
    def enhance_ontology(self):
        """Add all enhancements to the original ontology"""
        logger.info("Enhancing ontology with semantic knowledge...")
        
        initial_count = len(self.graph)
        total_added = 0
        
        # Add all semantic enhancements
        if self.semantic_knowledge:
            total_added += self.add_semantic_patterns()
            total_added += self.add_complexity_metrics()
            total_added += self.add_domain_concepts()
            total_added += self.add_business_rules()
        
        # Add documentation knowledge
        total_added += self.add_documentation_knowledge()
        
        final_count = len(self.graph)
        logger.info(f"Enhancement complete: {initial_count} -> {final_count} triples (+{total_added})")
        
        return final_count
    
    def save(self, output_path: str):
        """Save the merged ontology"""
        logger.info(f"Saving merged ontology to: {output_path}")
        self.graph.serialize(destination=output_path, format='xml')
        logger.info(f"Saved {len(self.graph)} triples")
        
    def get_statistics(self):
        """Get statistics about the merged ontology"""
        stats = {
            'total_triples': len(self.graph),
            'classes': set(),
            'individuals': set(),
            'properties': set()
        }
        
        for s, p, o in self.graph:
            if str(p) == 'http://www.w3.org/1999/02/22-rdf-syntax-ns#type':
                if str(o) == 'http://www.w3.org/2002/07/owl#Class':
                    stats['classes'].add(str(s))
                elif 'Property' in str(o):
                    stats['properties'].add(str(s))
                else:
                    stats['individuals'].add(str(s))
        
        return {
            'total_triples': stats['total_triples'],
            'classes': len(stats['classes']),
            'individuals': len(stats['individuals']),
            'properties': len(stats['properties'])
        }


def main():
    """Merge ontologies preserving all content"""
    print("🔀 MERGING OWL ONTOLOGIES")
    print("="*60)
    
    # Paths
    original_path = "/Users/javiergimeno/entornos/CodeSemio/rosetta_etl_complete_fixed_v2.owl"
    semantic_knowledge_path = "/Users/javiergimeno/entornos/CodeSemio_v2/phase2_semantic/semantic_knowledge.json"
    output_path = "/Users/javiergimeno/entornos/CodeSemio_v2/rosetta_etl_merged_complete.owl"
    
    # Check files exist
    if not Path(original_path).exists():
        print(f"❌ Original ontology not found: {original_path}")
        return
    
    # Create merger
    merger = OntologyMerger(original_path, semantic_knowledge_path)
    
    # Get initial statistics
    initial_stats = merger.get_statistics()
    print(f"\n📊 Initial ontology statistics:")
    print(f"   Total triples: {initial_stats['total_triples']}")
    print(f"   Classes: {initial_stats['classes']}")
    print(f"   Individuals: {initial_stats['individuals']}")
    print(f"   Properties: {initial_stats['properties']}")
    
    # Enhance with semantic knowledge
    final_count = merger.enhance_ontology()
    
    # Get final statistics
    final_stats = merger.get_statistics()
    print(f"\n📊 Final merged ontology statistics:")
    print(f"   Total triples: {final_stats['total_triples']}")
    print(f"   Classes: {final_stats['classes']}")
    print(f"   Individuals: {final_stats['individuals']}")
    print(f"   Properties: {final_stats['properties']}")
    
    # Save merged ontology
    merger.save(output_path)
    
    print(f"\n✅ Merged ontology saved to: {output_path}")
    print(f"   Preserved: {initial_stats['total_triples']} original triples")
    print(f"   Added: {final_stats['total_triples'] - initial_stats['total_triples']} new triples")
    print(f"   Total: {final_stats['total_triples']} triples")


if __name__ == "__main__":
    main()