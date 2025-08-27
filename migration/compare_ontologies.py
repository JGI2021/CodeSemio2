#!/usr/bin/env python3
"""
Compare OWL Ontologies
Analyzes differences between original and enhanced ontologies
"""

from rdflib import Graph
from pathlib import Path
import json


def load_ontology(path):
    """Load an OWL ontology file"""
    g = Graph()
    g.parse(path, format="xml")
    return g


def analyze_ontology(g, name):
    """Analyze an ontology and return statistics"""
    stats = {
        'name': name,
        'total_triples': len(g),
        'subjects': set(),
        'predicates': set(),
        'objects': set(),
        'classes': set(),
        'individuals': set(),
        'properties': set()
    }
    
    # Analyze triples
    for s, p, o in g:
        stats['subjects'].add(str(s))
        stats['predicates'].add(str(p))
        stats['objects'].add(str(o))
        
        # Check for classes
        if str(p) == 'http://www.w3.org/1999/02/22-rdf-syntax-ns#type':
            if str(o) == 'http://www.w3.org/2002/07/owl#Class':
                stats['classes'].add(str(s))
            elif str(o) != 'http://www.w3.org/2002/07/owl#ObjectProperty' and \
                 str(o) != 'http://www.w3.org/2002/07/owl#DatatypeProperty':
                stats['individuals'].add(str(s))
        
        # Check for properties
        if str(p) == 'http://www.w3.org/1999/02/22-rdf-syntax-ns#type' and \
           ('Property' in str(o)):
            stats['properties'].add(str(s))
    
    # Convert sets to counts
    return {
        'name': name,
        'total_triples': stats['total_triples'],
        'unique_subjects': len(stats['subjects']),
        'unique_predicates': len(stats['predicates']),
        'unique_objects': len(stats['objects']),
        'classes': len(stats['classes']),
        'individuals': len(stats['individuals']),
        'properties': len(stats['properties']),
        'class_names': sorted([s.split('#')[-1].split('/')[-1] for s in stats['classes']])[:10],
        'individual_names': sorted([s.split('#')[-1].split('/')[-1] for s in stats['individuals']])[:10]
    }


def compare_ontologies(original_path, enhanced_path):
    """Compare two ontologies"""
    print("🔍 COMPARING OWL ONTOLOGIES")
    print("="*60)
    
    # Load ontologies
    print(f"\nLoading original: {original_path}")
    g1 = load_ontology(original_path)
    stats1 = analyze_ontology(g1, "Original")
    
    print(f"Loading enhanced: {enhanced_path}")
    g2 = load_ontology(enhanced_path)
    stats2 = analyze_ontology(g2, "Enhanced")
    
    # Print comparison
    print("\n📊 ONTOLOGY STATISTICS:")
    print("-"*60)
    print(f"{'Metric':<25} {'Original':>15} {'Enhanced':>15} {'Difference':>15}")
    print("-"*60)
    
    metrics = [
        'total_triples',
        'unique_subjects', 
        'unique_predicates',
        'unique_objects',
        'classes',
        'individuals',
        'properties'
    ]
    
    for metric in metrics:
        val1 = stats1[metric]
        val2 = stats2[metric]
        diff = val2 - val1
        sign = '+' if diff >= 0 else ''
        print(f"{metric:<25} {val1:>15} {val2:>15} {sign}{diff:>14}")
    
    # Extract unique content
    print("\n🔎 CONTENT ANALYSIS:")
    print("-"*60)
    
    # Get all triples as strings for comparison
    triples1 = set()
    for s, p, o in g1:
        triples1.add(f"{s} | {p} | {o}")
    
    triples2 = set()
    for s, p, o in g2:
        triples2.add(f"{s} | {p} | {o}")
    
    only_in_original = triples1 - triples2
    only_in_enhanced = triples2 - triples1
    common = triples1 & triples2
    
    print(f"Triples only in original: {len(only_in_original)}")
    print(f"Triples only in enhanced: {len(only_in_enhanced)}")
    print(f"Common triples: {len(common)}")
    
    # Sample unique content from original
    print("\n📝 Sample triples ONLY in original (first 5):")
    for triple in list(only_in_original)[:5]:
        parts = triple.split(' | ')
        subject = parts[0].split('#')[-1].split('/')[-1]
        predicate = parts[1].split('#')[-1].split('/')[-1]
        obj = parts[2].split('#')[-1].split('/')[-1]
        print(f"  {subject[:30]} -> {predicate[:20]} -> {obj[:30]}")
    
    print("\n📝 Sample triples ONLY in enhanced (first 5):")
    for triple in list(only_in_enhanced)[:5]:
        parts = triple.split(' | ')
        subject = parts[0].split('#')[-1].split('/')[-1]
        predicate = parts[1].split('#')[-1].split('/')[-1]
        obj = parts[2].split('#')[-1].split('/')[-1]
        print(f"  {subject[:30]} -> {predicate[:20]} -> {obj[:30]}")
    
    # Check for specific content
    print("\n🔍 SPECIFIC CONTENT CHECK:")
    print("-"*60)
    
    # Check for functions
    functions_original = set()
    functions_enhanced = set()
    
    for s, p, o in g1:
        if 'function' in str(s).lower() or 'Function' in str(o):
            functions_original.add(str(s).split('#')[-1].split('/')[-1])
    
    for s, p, o in g2:
        if 'function' in str(s).lower() or 'Function' in str(o):
            functions_enhanced.add(str(s).split('#')[-1].split('/')[-1])
    
    print(f"Functions in original: {len(functions_original)}")
    print(f"Functions in enhanced: {len(functions_enhanced)}")
    
    missing_functions = functions_original - functions_enhanced
    if missing_functions:
        print(f"\n⚠️ Functions missing in enhanced: {len(missing_functions)}")
        for func in list(missing_functions)[:10]:
            print(f"  - {func}")
    
    return stats1, stats2


def main():
    # Paths to ontologies
    original_path = "/Users/javiergimeno/entornos/CodeSemio/rosetta_etl_complete_fixed_v2.owl"
    enhanced_path = "/Users/javiergimeno/entornos/CodeSemio_v2/rosetta_etl_merged_complete.owl"
    
    # Check if files exist
    if not Path(original_path).exists():
        print(f"❌ Original ontology not found: {original_path}")
        return
    
    if not Path(enhanced_path).exists():
        print(f"❌ Enhanced ontology not found: {enhanced_path}")
        return
    
    # Compare
    stats1, stats2 = compare_ontologies(original_path, enhanced_path)
    
    # Recommendations
    print("\n💡 RECOMMENDATIONS:")
    print("-"*60)
    
    if stats1['total_triples'] > stats2['total_triples']:
        print("⚠️ Original has MORE triples - may be missing content in enhanced")
        print("   Consider importing missing elements from original")
    else:
        print("✅ Enhanced has more triples - good enrichment")
    
    if stats1['individuals'] > stats2['individuals']:
        print("⚠️ Original has more individuals - check if all functions were imported")
    
    print("\n📋 Next steps:")
    print("1. Import missing functions from original")
    print("2. Preserve all original relationships")
    print("3. Add new semantic knowledge on top")


if __name__ == "__main__":
    main()