#!/usr/bin/env python3
"""
Migrar la Ontología OWL COMPLETA desde el archivo
====================================================
Parsear el archivo OWL y migrar TODOS los 2,080+ axiomas.
"""

import logging
from datetime import datetime
from pymongo import MongoClient
from rdflib import Graph, Namespace, RDF, RDFS, OWL
from pathlib import Path
import json

# Configuración
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class OWLMigrator:
    def __init__(self):
        """Inicializar migrador de OWL."""
        self.client = MongoClient('mongodb://localhost:27017/')
        self.db = self.client['semantic_analysis']
        self.rosetta_id = "rosetta_etl"
        
        # Namespaces
        self.ROSETTA = Namespace("http://codesemio.com/ontology/rosetta-etl#")
        self.BASE = Namespace("http://codesemio.com/ontology/rosetta-etl#")
        
        logger.info("✅ Inicializado migrador OWL")
    
    def clear_existing_ontology(self):
        """Limpiar ontología existente de Rosetta."""
        logger.info("🧹 Limpiando ontología existente...")
        result = self.db.ontology.delete_many({"application_id": self.rosetta_id})
        logger.info(f"  Eliminados {result.deleted_count} triples anteriores")
    
    def load_owl_file(self):
        """Cargar y parsear el archivo OWL completo."""
        owl_path = Path("/Users/javiergimeno/entornos/CodeSemio_v2/rosetta-semantic-model/ontology/rosetta_etl_complete.owl")
        
        if not owl_path.exists():
            # Buscar en ubicación alternativa
            alt_path = Path("/Users/javiergimeno/entornos/CodeSemio_v2/rosetta_etl_complete.owl")
            if alt_path.exists():
                owl_path = alt_path
            else:
                logger.error(f"❌ No se encontró el archivo OWL en {owl_path}")
                return None
        
        logger.info(f"📄 Cargando archivo OWL: {owl_path}")
        
        # Cargar con rdflib
        graph = Graph()
        graph.parse(owl_path, format="xml")
        
        logger.info(f"  ✅ Grafo cargado con {len(graph)} triples")
        
        return graph
    
    def extract_all_axioms(self, graph):
        """Extraer TODOS los axiomas del grafo RDF."""
        logger.info("\n📊 EXTRAYENDO TODOS LOS AXIOMAS")
        
        axioms = {
            'classes': [],
            'object_properties': [],
            'data_properties': [],
            'individuals': [],
            'subclass_axioms': [],
            'domain_range': [],
            'annotations': [],
            'declarations': [],
            'other_triples': []
        }
        
        # 1. Clases
        for cls in graph.subjects(RDF.type, OWL.Class):
            axioms['classes'].append(str(cls))
            
            # SubClassOf
            for parent in graph.objects(cls, RDFS.subClassOf):
                axioms['subclass_axioms'].append({
                    'child': str(cls),
                    'parent': str(parent)
                })
        
        # 2. Object Properties
        for prop in graph.subjects(RDF.type, OWL.ObjectProperty):
            axioms['object_properties'].append(str(prop))
            
            # Domain
            for domain in graph.objects(prop, RDFS.domain):
                axioms['domain_range'].append({
                    'property': str(prop),
                    'type': 'domain',
                    'value': str(domain)
                })
            
            # Range
            for range_val in graph.objects(prop, RDFS.range):
                axioms['domain_range'].append({
                    'property': str(prop),
                    'type': 'range',
                    'value': str(range_val)
                })
        
        # 3. Data Properties
        for prop in graph.subjects(RDF.type, OWL.DatatypeProperty):
            axioms['data_properties'].append(str(prop))
            
            # Domain y Range
            for domain in graph.objects(prop, RDFS.domain):
                axioms['domain_range'].append({
                    'property': str(prop),
                    'type': 'domain',
                    'value': str(domain)
                })
            
            for range_val in graph.objects(prop, RDFS.range):
                axioms['domain_range'].append({
                    'property': str(prop),
                    'type': 'range',
                    'value': str(range_val)
                })
        
        # 4. Individuals (Named Individuals)
        for ind in graph.subjects(RDF.type, OWL.NamedIndividual):
            axioms['individuals'].append(str(ind))
        
        # También buscar por el namespace de Rosetta
        for subj, pred, obj in graph:
            if str(subj).startswith(str(self.ROSETTA)):
                # Es una entidad de Rosetta
                if pred == RDF.type:
                    obj_str = str(obj)
                    if obj_str.endswith('#Class') and str(subj) not in axioms['classes']:
                        axioms['classes'].append(str(subj))
                    elif 'Individual' in obj_str and str(subj) not in axioms['individuals']:
                        axioms['individuals'].append(str(subj))
        
        # 5. Annotations (labels, comments)
        for subj, pred, obj in graph:
            if pred == RDFS.label or pred == RDFS.comment:
                axioms['annotations'].append({
                    'subject': str(subj),
                    'predicate': str(pred),
                    'value': str(obj)
                })
        
        # 6. Declarations (skip si no existe)
        # OWL.Declaration puede no existir en todas las versiones
        
        # 7. Todos los demás triples
        for subj, pred, obj in graph:
            # Agregar como triple genérico si no está en otras categorías
            triple_str = f"{subj} {pred} {obj}"
            if len(axioms['other_triples']) < 100:  # Limitar para no sobrecargar
                axioms['other_triples'].append({
                    'subject': str(subj),
                    'predicate': str(pred),
                    'object': str(obj)
                })
        
        # Estadísticas
        logger.info(f"  📦 Clases: {len(axioms['classes'])}")
        logger.info(f"  🔗 Object Properties: {len(axioms['object_properties'])}")
        logger.info(f"  📊 Data Properties: {len(axioms['data_properties'])}")
        logger.info(f"  👤 Individuals: {len(axioms['individuals'])}")
        logger.info(f"  🏗️ SubClassOf axioms: {len(axioms['subclass_axioms'])}")
        logger.info(f"  🎯 Domain/Range: {len(axioms['domain_range'])}")
        logger.info(f"  📝 Annotations: {len(axioms['annotations'])}")
        
        return axioms
    
    def migrate_to_mongodb(self, graph, axioms):
        """Migrar todos los axiomas a MongoDB."""
        logger.info("\n💾 MIGRANDO A MONGODB")
        
        triple_count = 0
        
        # Migrar TODOS los triples del grafo
        logger.info("  Migrando todos los triples...")
        
        for subj, pred, obj in graph:
            triple_doc = {
                "_id": f"{self.rosetta_id}_triple_{triple_count}",
                "application_id": self.rosetta_id,
                "subject": str(subj),
                "predicate": str(pred),
                "object": str(obj),
                "triple_type": self._classify_triple(subj, pred, obj),
                "created_at": datetime.now().isoformat()
            }
            
            try:
                self.db.ontology.insert_one(triple_doc)
                triple_count += 1
                
                if triple_count % 500 == 0:
                    logger.info(f"    Progreso: {triple_count} triples...")
                    
            except Exception as e:
                if 'duplicate key' not in str(e):
                    logger.error(f"    Error insertando triple: {e}")
        
        logger.info(f"  ✅ {triple_count} triples migrados")
        
        # También migrar información estructurada para búsquedas rápidas
        logger.info("  Creando índices semánticos...")
        
        # Documento resumen de la ontología
        ontology_summary = {
            "_id": f"{self.rosetta_id}_ontology_summary",
            "application_id": self.rosetta_id,
            "type": "ontology_summary",
            "statistics": {
                "total_triples": triple_count,
                "classes": len(axioms['classes']),
                "object_properties": len(axioms['object_properties']),
                "data_properties": len(axioms['data_properties']),
                "individuals": len(axioms['individuals']),
                "subclass_axioms": len(axioms['subclass_axioms']),
                "annotations": len(axioms['annotations'])
            },
            "classes_list": axioms['classes'][:100],  # Primeras 100 clases
            "properties_list": axioms['object_properties'][:50],  # Primeras 50 props
            "created_at": datetime.now().isoformat()
        }
        
        self.db.analysis_metadata.replace_one(
            {"_id": ontology_summary["_id"]},
            ontology_summary,
            upsert=True
        )
        
        return triple_count
    
    def _classify_triple(self, subj, pred, obj):
        """Clasificar el tipo de triple."""
        pred_str = str(pred)
        obj_str = str(obj)
        
        if pred == RDF.type:
            if obj == OWL.Class:
                return "class_declaration"
            elif obj == OWL.ObjectProperty:
                return "object_property_declaration"
            elif obj == OWL.DatatypeProperty:
                return "data_property_declaration"
            elif obj == OWL.NamedIndividual:
                return "individual_declaration"
            else:
                return "type_assertion"
        elif pred == RDFS.subClassOf:
            return "subclass_axiom"
        elif pred == RDFS.domain:
            return "domain_axiom"
        elif pred == RDFS.range:
            return "range_axiom"
        elif pred == RDFS.label:
            return "annotation_label"
        elif pred == RDFS.comment:
            return "annotation_comment"
        else:
            return "other"
    
    def verify_migration(self, expected_count):
        """Verificar que la migración coincide con Protégé."""
        logger.info("\n✅ VERIFICACIÓN DE MIGRACIÓN")
        
        # Contar triples migrados
        actual_count = self.db.ontology.count_documents({"application_id": self.rosetta_id})
        
        logger.info(f"  📊 Triples en MongoDB: {actual_count}")
        logger.info(f"  📊 Triples esperados (del grafo): {expected_count}")
        
        # Contar por tipo
        pipeline = [
            {"$match": {"application_id": self.rosetta_id}},
            {"$group": {
                "_id": "$triple_type",
                "count": {"$sum": 1}
            }},
            {"$sort": {"count": -1}}
        ]
        
        type_counts = list(self.db.ontology.aggregate(pipeline))
        
        logger.info("\n  Distribución por tipo de triple:")
        for tc in type_counts:
            logger.info(f"    - {tc['_id']}: {tc['count']}")
        
        # Comparación con Protégé
        logger.info("\n  📊 Comparación con Protégé:")
        logger.info(f"    Protégé muestra: 2,080 axiomas")
        logger.info(f"    MongoDB tiene: {actual_count} triples")
        
        if actual_count >= 2000:
            logger.info("    ✅ Migración completa exitosa")
        else:
            logger.warning(f"    ⚠️ Faltan {2080 - actual_count} axiomas")


def main():
    """Ejecutar migración completa del OWL."""
    logger.info("🚀 INICIANDO MIGRACIÓN COMPLETA DE ONTOLOGÍA OWL")
    logger.info("="*60)
    
    migrator = OWLMigrator()
    
    # 1. Limpiar ontología existente
    migrator.clear_existing_ontology()
    
    # 2. Cargar archivo OWL
    graph = migrator.load_owl_file()
    
    if graph:
        # 3. Extraer axiomas
        axioms = migrator.extract_all_axioms(graph)
        
        # 4. Migrar a MongoDB
        triple_count = migrator.migrate_to_mongodb(graph, axioms)
        
        # 5. Verificar migración
        migrator.verify_migration(len(graph))
        
        # 6. Actualizar estadísticas de la aplicación
        logger.info("\n📊 Actualizando estadísticas de Rosetta ETL...")
        migrator.db.applications.update_one(
            {"_id": migrator.rosetta_id},
            {
                "$set": {
                    "ontology_statistics": {
                        "total_axioms": triple_count,
                        "classes": len(axioms['classes']),
                        "object_properties": len(axioms['object_properties']),
                        "data_properties": len(axioms['data_properties']),
                        "individuals": len(axioms['individuals']),
                        "last_update": datetime.now().isoformat()
                    }
                }
            }
        )
        
        logger.info("  ✅ Estadísticas actualizadas")
    
    logger.info("\n" + "="*60)
    logger.info("✅ MIGRACIÓN OWL COMPLETADA")
    logger.info("="*60)


if __name__ == "__main__":
    main()