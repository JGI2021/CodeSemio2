#!/usr/bin/env python3
"""
Fix missing classes in merged ontology
Adds the proper class hierarchy shown in the Protege image
"""

from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, URIRef
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def add_missing_classes(owl_path: str, output_path: str):
    """Add missing classes to the ontology"""
    
    # Load existing ontology
    logger.info(f"Loading ontology from: {owl_path}")
    g = Graph()
    g.parse(owl_path, format="xml")
    initial_count = len(g)
    
    # Define namespaces
    ROSETTA = Namespace("http://codesemio.com/ontology/rosetta-etl#")
    DB = Namespace("http://codesemio.com/ontology/rosetta-database#")
    
    # Bind prefixes
    g.bind("rosetta", ROSETTA)
    g.bind("db", DB)
    g.bind("owl", OWL)
    g.bind("rdfs", RDFS)
    
    # Main top-level classes that should exist
    main_classes = {
        'BusinessRule': 'Business rules extracted from code',
        'ETLPattern': 'Common ETL patterns identified',
        'Function': 'JavaScript functions in codebase',
        'MongoDBCollection': 'MongoDB database collections',
        'ProcessComponent': 'Components used in ETL processes',
        'Workspaces': 'User workspaces for processes'
    }
    
    # MongoDB Collection subclasses
    mongodb_collections = {
        'Clusterings': 'Data clustering operations',
        'DataFunctions': 'Data loading and generation functions',
        'DataProcesses': 'ETL process definitions',
        'Filters': 'Filter operations on data',
        'Joins': 'Join operations between datasets',
        'Planifications': 'Process scheduling and planning',
        'ProcessExecs': 'Process execution records',
        'ProcessNodeExecs': 'Individual node execution records',
        'Sorts': 'Data sorting operations',
        'Splits': 'Data splitting operations',
        'Structures': 'Data structure definitions',
        'Transformations': 'Data transformation operations'
    }
    
    # Process Component subclasses
    process_components = {
        'ClusteringComponent': 'Component for clustering data',
        'FilterComponent': 'Component for filtering data',
        'GenerationComponent': 'Component for generating data',
        'JoinComponent': 'Component for joining datasets',
        'LoadComponent': 'Component for loading data',
        'SortComponent': 'Component for sorting data',
        'SplitComponent': 'Component for splitting data',
        'TransformationComponent': 'Component for transforming data'
    }
    
    added_count = 0
    
    # Add main classes
    logger.info("Adding main classes...")
    for class_name, description in main_classes.items():
        class_uri = ROSETTA[class_name]
        if not any(s == class_uri and p == RDF.type and o == OWL.Class for s, p, o in g):
            g.add((class_uri, RDF.type, OWL.Class))
            g.add((class_uri, RDFS.label, Literal(class_name)))
            g.add((class_uri, RDFS.comment, Literal(description)))
            added_count += 3
            logger.info(f"  Added class: {class_name}")
    
    # Add MongoDB Collection as main class if not exists
    mongo_collection_uri = ROSETTA['MongoDBCollection']
    if not any(s == mongo_collection_uri for s, p, o in g):
        g.add((mongo_collection_uri, RDF.type, OWL.Class))
        g.add((mongo_collection_uri, RDFS.label, Literal("MongoDB Collection")))
        g.add((mongo_collection_uri, RDFS.comment, Literal("Base class for all MongoDB collections")))
        g.add((mongo_collection_uri, RDFS.subClassOf, OWL.Thing))
        added_count += 4
    
    # Add MongoDB collection subclasses
    logger.info("Adding MongoDB collection subclasses...")
    for coll_name, description in mongodb_collections.items():
        coll_uri = DB[coll_name]
        if not any(s == coll_uri and p == RDF.type and o == OWL.Class for s, p, o in g):
            g.add((coll_uri, RDF.type, OWL.Class))
            g.add((coll_uri, RDFS.label, Literal(coll_name)))
            g.add((coll_uri, RDFS.comment, Literal(description)))
            g.add((coll_uri, RDFS.subClassOf, mongo_collection_uri))
            added_count += 4
            logger.info(f"  Added MongoDB collection: {coll_name}")
    
    # Add Process Component as main class if not exists
    process_component_uri = ROSETTA['ProcessComponent']
    if not any(s == process_component_uri for s, p, o in g):
        g.add((process_component_uri, RDF.type, OWL.Class))
        g.add((process_component_uri, RDFS.label, Literal("Process Component")))
        g.add((process_component_uri, RDFS.comment, Literal("Base class for all process components")))
        g.add((process_component_uri, RDFS.subClassOf, OWL.Thing))
        added_count += 4
    
    # Add Process Component subclasses
    logger.info("Adding Process Component subclasses...")
    for comp_name, description in process_components.items():
        comp_uri = ROSETTA[comp_name]
        if not any(s == comp_uri and p == RDF.type and o == OWL.Class for s, p, o in g):
            g.add((comp_uri, RDF.type, OWL.Class))
            g.add((comp_uri, RDFS.label, Literal(comp_name)))
            g.add((comp_uri, RDFS.comment, Literal(description)))
            g.add((comp_uri, RDFS.subClassOf, process_component_uri))
            added_count += 4
            logger.info(f"  Added component: {comp_name}")
    
    # Save updated ontology
    final_count = len(g)
    logger.info(f"\nOntology updated: {initial_count} -> {final_count} triples (+{added_count})")
    
    g.serialize(destination=output_path, format='xml')
    logger.info(f"Saved to: {output_path}")
    
    return added_count


def verify_hierarchy(owl_path: str):
    """Verify the class hierarchy is correct"""
    g = Graph()
    g.parse(owl_path, format="xml")
    
    ROSETTA = Namespace("http://codesemio.com/ontology/rosetta-etl#")
    DB = Namespace("http://codesemio.com/ontology/rosetta-database#")
    
    # Check hierarchy
    print("\n🔍 VERIFYING CLASS HIERARCHY:")
    print("-" * 60)
    
    # Get all classes with their superclasses
    class_hierarchy = {}
    for s, p, o in g:
        if p == RDFS.subClassOf:
            subclass = str(s).split('#')[-1].split('/')[-1]
            superclass = str(o).split('#')[-1].split('/')[-1]
            if subclass not in class_hierarchy:
                class_hierarchy[subclass] = []
            class_hierarchy[subclass].append(superclass)
    
    # Check MongoDB Collections
    mongo_subs = []
    for cls, supers in class_hierarchy.items():
        if 'MongoDBCollection' in supers:
            mongo_subs.append(cls)
    
    print(f"\n📦 MongoDB Collection subclasses ({len(mongo_subs)}):")
    for sub in sorted(mongo_subs):
        print(f"  ├─ {sub}")
    
    # Check Process Components
    comp_subs = []
    for cls, supers in class_hierarchy.items():
        if 'ProcessComponent' in supers:
            comp_subs.append(cls)
    
    print(f"\n🔧 Process Component subclasses ({len(comp_subs)}):")
    for sub in sorted(comp_subs):
        print(f"  ├─ {sub}")
    
    # Count all classes
    all_classes = set()
    for s, p, o in g:
        if p == RDF.type and o == OWL.Class:
            all_classes.add(str(s).split('#')[-1].split('/')[-1])
    
    print(f"\n📊 Total classes: {len(all_classes)}")
    
    # Check for main classes
    main_classes = ['BusinessRule', 'ETLPattern', 'Function', 'MongoDBCollection', 'ProcessComponent', 'Workspaces']
    print(f"\n✓ Main classes present:")
    for cls in main_classes:
        present = cls in all_classes
        symbol = "✅" if present else "❌"
        print(f"  {symbol} {cls}")


def main():
    print("🔧 FIXING ONTOLOGY CLASS HIERARCHY")
    print("="*60)
    
    input_path = "/Users/javiergimeno/entornos/CodeSemio_v2/rosetta_etl_merged_complete.owl"
    output_path = "/Users/javiergimeno/entornos/CodeSemio_v2/rosetta_etl_fixed_hierarchy.owl"
    
    # Add missing classes
    added = add_missing_classes(input_path, output_path)
    
    # Verify hierarchy
    verify_hierarchy(output_path)
    
    print(f"\n✅ Fixed ontology saved to: {output_path}")
    print(f"   Added {added} triples for missing classes")


if __name__ == "__main__":
    main()