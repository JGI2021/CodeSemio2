#!/usr/bin/env python3
"""
Add ALL MongoDB Collections from Rosetta to OWL Ontology
Complete list from Notion documentation
"""

import logging
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, URIRef
from rdflib.namespace import XSD

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CompleteCollectionsEnhancer:
    """Add all MongoDB collections to ontology"""
    
    def __init__(self, owl_path: str):
        # Load existing ontology
        logger.info(f"Loading ontology from: {owl_path}")
        self.graph = Graph()
        self.graph.parse(owl_path, format="xml")
        
        # Define namespaces
        self.ROSETTA = Namespace("http://codesemio.com/ontology/rosetta-etl#")
        self.DB = Namespace("http://codesemio.com/ontology/rosetta-database#")
        
        # Bind prefixes
        self.graph.bind("rosetta", self.ROSETTA)
        self.graph.bind("db", self.DB)
        self.graph.bind("owl", OWL)
        self.graph.bind("rdfs", RDFS)
        
    def add_all_collections(self):
        """Add ALL MongoDB collections from Rosetta"""
        logger.info("Adding all MongoDB collections...")
        
        # Complete list of collections from Notion documentation
        collections = {
            # Core Process Collections
            'dataprocesses': {
                'description': 'ETL processes defined in Rosetta',
                'indexes': ['_id unique'],
                'category': 'process'
            },
            'companies': {
                'description': 'Company information and ownership',
                'indexes': ['_id unique'],
                'category': 'organizational'
            },
            'workspaces': {
                'description': 'Workspaces where all elements are stored',
                'indexes': ['_id unique'],
                'category': 'organizational'
            },
            
            # Data Function Collections
            'datafunctions': {
                'description': 'Data loading and generation functions',
                'indexes': ['_id unique'],
                'category': 'function'
            },
            'datagenerations': {
                'description': 'Data generation functions',
                'indexes': ['_id unique'],
                'category': 'function'
            },
            'dataloads': {
                'description': 'Data loading functions',
                'indexes': ['_id unique'],
                'category': 'function'
            },
            
            # Transformation Collections
            'transformations': {
                'description': 'Transformations between structures with business logic',
                'indexes': ['_id unique'],
                'category': 'transformation'
            },
            'structures': {
                'description': 'Data field definitions and schemas',
                'indexes': ['_id unique'],
                'category': 'schema'
            },
            
            # Operation Collections
            'sorts': {
                'description': 'Data sorting operations',
                'indexes': ['_id unique'],
                'category': 'operation'
            },
            'filters': {
                'description': 'Data filtering operations',
                'indexes': ['_id unique'],
                'category': 'operation'
            },
            'clusterings': {
                'description': 'Data grouping/clustering operations',
                'indexes': ['_id unique', 'name_1 unique'],
                'category': 'operation'
            },
            'joins': {
                'description': 'Data join operations between datasets',
                'indexes': ['_id unique'],
                'category': 'operation'
            },
            'splits': {
                'description': 'Data splitting operations',
                'indexes': ['_id unique'],
                'category': 'operation'
            },
            
            # Infrastructure Collections
            'databaseconnections': {
                'description': 'Database connections used by Rosetta data functions',
                'indexes': ['_id unique'],
                'category': 'infrastructure'
            },
            'folders': {
                'description': 'FTP and normal folders for planification definitions',
                'indexes': ['_id unique'],
                'category': 'infrastructure'
            },
            
            # Logic Collections
            'functions': {
                'description': 'Logical functions used by Rosetta',
                'indexes': ['_id unique'],
                'category': 'logic'
            },
            'manualmodifications': {
                'description': 'Manual data modifications',
                'indexes': ['_id unique'],
                'category': 'manual'
            },
            
            # Execution Collections
            'planifications': {
                'description': 'Scheduled process executions',
                'indexes': ['_id unique'],
                'category': 'execution'
            },
            'planificationexecs': {
                'description': 'Planification execution records',
                'indexes': ['_id unique', 'creation_01 null'],
                'category': 'execution'
            },
            'processexecs': {
                'description': 'Process execution records',
                'indexes': ['_id unique', 'dataProcess_1_creation_-1 compound'],
                'category': 'execution'
            },
            'processnodeexecs': {
                'description': 'Individual node execution records',
                'indexes': ['_id unique'],
                'category': 'execution'
            },
            
            # User Management
            'users': {
                'description': 'System users',
                'indexes': ['_id unique'],
                'category': 'user'
            }
        }
        
        # Check if MongoDBCollection class exists
        mongo_collection_uri = self.DB.MongoDBCollection
        if not any(s == mongo_collection_uri and p == RDF.type and o == OWL.Class for s, p, o in self.graph):
            self.graph.add((mongo_collection_uri, RDF.type, OWL.Class))
            self.graph.add((mongo_collection_uri, RDFS.label, Literal("MongoDB Collection")))
            self.graph.add((mongo_collection_uri, RDFS.comment, 
                           Literal("Base class for all MongoDB collections in Rosetta")))
        
        # Create category classes
        categories = {
            'ProcessCollection': 'Collections related to ETL processes',
            'OrganizationalCollection': 'Collections for organizational structure',
            'FunctionCollection': 'Collections for data functions',
            'TransformationCollection': 'Collections for transformations',
            'SchemaCollection': 'Collections for data schemas',
            'OperationCollection': 'Collections for data operations',
            'InfrastructureCollection': 'Collections for infrastructure elements',
            'LogicCollection': 'Collections for logical functions',
            'ManualCollection': 'Collections for manual operations',
            'ExecutionCollection': 'Collections for execution tracking',
            'UserCollection': 'Collections for user management'
        }
        
        for cat_name, cat_desc in categories.items():
            cat_uri = self.DB[cat_name]
            if not any(s == cat_uri for s, p, o in self.graph):
                self.graph.add((cat_uri, RDF.type, OWL.Class))
                self.graph.add((cat_uri, RDFS.subClassOf, mongo_collection_uri))
                self.graph.add((cat_uri, RDFS.label, Literal(cat_name)))
                self.graph.add((cat_uri, RDFS.comment, Literal(cat_desc)))
        
        # Add each collection
        added = 0
        for coll_name, coll_info in collections.items():
            # Create collection class
            coll_uri = self.DB[coll_name]
            
            # Skip if already exists
            if any(s == coll_uri and p == RDF.type for s, p, o in self.graph):
                logger.info(f"  Skipping existing collection: {coll_name}")
                continue
            
            # Determine parent category
            category_map = {
                'process': 'ProcessCollection',
                'organizational': 'OrganizationalCollection',
                'function': 'FunctionCollection',
                'transformation': 'TransformationCollection',
                'schema': 'SchemaCollection',
                'operation': 'OperationCollection',
                'infrastructure': 'InfrastructureCollection',
                'logic': 'LogicCollection',
                'manual': 'ManualCollection',
                'execution': 'ExecutionCollection',
                'user': 'UserCollection'
            }
            
            parent_class = self.DB[category_map.get(coll_info['category'], 'MongoDBCollection')]
            
            # Add collection as class
            self.graph.add((coll_uri, RDF.type, OWL.Class))
            self.graph.add((coll_uri, RDFS.subClassOf, parent_class))
            self.graph.add((coll_uri, RDFS.label, Literal(coll_name)))
            self.graph.add((coll_uri, RDFS.comment, Literal(coll_info['description'])))
            
            # Add indexes as properties
            for index in coll_info['indexes']:
                index_prop = self.DB[f"{coll_name}_index"]
                self.graph.add((coll_uri, index_prop, Literal(index)))
            
            # Add collection name property
            self.graph.add((coll_uri, self.DB.collectionName, Literal(coll_name)))
            
            added += 5 + len(coll_info['indexes'])
            logger.info(f"  Added collection: {coll_name} (category: {coll_info['category']})")
        
        logger.info(f"Added {added} collection triples")
        return added
    
    def add_collection_relationships(self):
        """Add relationships between collections"""
        logger.info("Adding collection relationships...")
        
        relationships = {
            # Process relationships
            ('dataprocesses', 'workspaces', 'belongsToWorkspace'),
            ('dataprocesses', 'companies', 'ownedByCompany'),
            ('dataprocesses', 'processexecs', 'hasExecutions'),
            
            # Function relationships
            ('datafunctions', 'structures', 'producesStructure'),
            ('datafunctions', 'databaseconnections', 'usesConnection'),
            ('datagenerations', 'datafunctions', 'isTypeOf'),
            ('dataloads', 'datafunctions', 'isTypeOf'),
            
            # Transformation relationships
            ('transformations', 'structures', 'transformsFromStructure'),
            ('transformations', 'structures', 'transformsToStructure'),
            ('transformations', 'functions', 'usesFunction'),
            
            # Operation relationships
            ('filters', 'structures', 'filtersStructure'),
            ('sorts', 'structures', 'sortsStructure'),
            ('joins', 'structures', 'joinsStructures'),
            ('splits', 'structures', 'splitsStructure'),
            ('clusterings', 'structures', 'clustersStructure'),
            
            # Execution relationships
            ('planifications', 'dataprocesses', 'schedulesProcess'),
            ('planifications', 'planificationexecs', 'hasExecutions'),
            ('processexecs', 'dataprocesses', 'executesProcess'),
            ('processexecs', 'processnodeexecs', 'hasNodeExecutions'),
            ('processnodeexecs', 'processexecs', 'belongsToExecution'),
            
            # User relationships
            ('users', 'companies', 'belongsToCompany'),
            ('users', 'workspaces', 'hasAccessToWorkspace'),
            
            # Manual modifications
            ('manualmodifications', 'structures', 'modifiesStructure'),
            ('manualmodifications', 'users', 'performedByUser')
        }
        
        added = 0
        for source, target, rel_name in relationships:
            rel_uri = self.DB[rel_name]
            
            # Skip if already exists
            if any(s == rel_uri for s, p, o in self.graph):
                continue
            
            self.graph.add((rel_uri, RDF.type, OWL.ObjectProperty))
            self.graph.add((rel_uri, RDFS.label, Literal(rel_name)))
            self.graph.add((rel_uri, RDFS.domain, self.DB[source]))
            self.graph.add((rel_uri, RDFS.range, self.DB[target]))
            self.graph.add((rel_uri, RDFS.comment, 
                           Literal(f"Relationship from {source} to {target}")))
            added += 5
        
        logger.info(f"Added {added} relationship triples")
        return added
    
    def enhance_ontology(self):
        """Add all collection enhancements"""
        logger.info("Enhancing ontology with complete MongoDB collections...")
        
        initial_count = len(self.graph)
        total_added = 0
        
        # Add all enhancements
        total_added += self.add_all_collections()
        total_added += self.add_collection_relationships()
        
        final_count = len(self.graph)
        logger.info(f"Ontology enhanced: {initial_count} -> {final_count} triples (+{total_added})")
        
        return final_count
    
    def save(self, output_path: str):
        """Save enhanced ontology"""
        logger.info(f"Saving enhanced ontology to: {output_path}")
        self.graph.serialize(destination=output_path, format='xml')
        logger.info(f"Saved {len(self.graph)} triples")
    
    def verify_collections(self):
        """Verify all collections are present"""
        expected_collections = [
            'dataprocesses', 'companies', 'workspaces', 'datafunctions',
            'transformations', 'structures', 'sorts', 'filters', 'clusterings',
            'joins', 'databaseconnections', 'folders', 'splits', 'functions',
            'datagenerations', 'dataloads', 'manualmodifications',
            'planifications', 'planificationexecs', 'processexecs',
            'processnodeexecs', 'users'
        ]
        
        present_collections = []
        for s, p, o in self.graph:
            if p == RDF.type and o == OWL.Class:
                name = str(s).split('#')[-1].split('/')[-1]
                if name in expected_collections:
                    present_collections.append(name)
        
        print("\n✅ VERIFICATION: MongoDB Collections in Ontology")
        print("-" * 50)
        for coll in expected_collections:
            if coll in present_collections:
                print(f"  ✅ {coll}")
            else:
                print(f"  ❌ {coll} (MISSING)")
        
        print(f"\nTotal: {len(present_collections)}/{len(expected_collections)} collections")


def main():
    """Add all MongoDB collections to OWL"""
    print("🔀 ADDING ALL MONGODB COLLECTIONS")
    print("="*60)
    
    # Paths
    input_path = "/Users/javiergimeno/entornos/CodeSemio_v2/rosetta_etl_complete_final.owl"
    output_path = "/Users/javiergimeno/entornos/CodeSemio_v2/rosetta_etl_complete_all_collections.owl"
    
    # Check input exists
    if not Path(input_path).exists():
        print(f"❌ Input ontology not found: {input_path}")
        return
    
    # Create enhancer
    enhancer = CompleteCollectionsEnhancer(input_path)
    
    # Enhance ontology
    final_count = enhancer.enhance_ontology()
    
    # Save enhanced ontology
    enhancer.save(output_path)
    
    # Verify collections
    enhancer.verify_collections()
    
    print(f"\n✅ Complete ontology saved to: {output_path}")
    print(f"   Total triples: {final_count}")


if __name__ == "__main__":
    main()