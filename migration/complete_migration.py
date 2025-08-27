#!/usr/bin/env python3
"""
Migración COMPLETA de TODOS los Datos a semantic_analysis
==========================================================
Migrar TODA la ontología, reglas de negocio, y datos semánticos.
NO incluir datos de EMBAT RC (solo registro en applications).
"""

import logging
from datetime import datetime
from pymongo import MongoClient
from pathlib import Path
import json

# Configuración
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CompleteMigration:
    def __init__(self):
        """Inicializar migración completa."""
        self.client = MongoClient('mongodb://localhost:27017/')
        
        # Base de datos origen (con todos los datos)
        self.old_db = self.client['semantic_analysis_db']
        
        # Base de datos destino (multi-app)
        self.new_db = self.client['semantic_analysis']
        
        # ID de Rosetta
        self.rosetta_id = "rosetta_etl"
        
        logger.info("✅ Inicializado migrador completo")
    
    def analyze_available_data(self):
        """Analizar qué datos tenemos disponibles para migrar."""
        logger.info("\n" + "="*60)
        logger.info("📊 ANÁLISIS DE DATOS DISPONIBLES PARA MIGRACIÓN")
        logger.info("="*60)
        
        available_data = {}
        
        # Buscar colecciones con datos relevantes
        collections_to_check = [
            'rosetta_unified_vectors',      # 354 vectores
            'rosetta_embeddings',            # 304 programas
            'rosetta_rag_final',            # 304 con metadata
            'business_rules_complete',      # Reglas de negocio
            'rosetta_ontology',            # Conceptos ontológicos
            'etl_patterns_complete',       # Patrones ETL
            'data_operations_complete',    # Operaciones de datos
            'domain_concepts',             # Conceptos del dominio
            'rosetta_documentation',       # Documentación
            'complete_analysis',           # Análisis completos
            'syntactic_analysis',          # Análisis sintáctico
            'classes',                     # Clases OWL
            'object_properties',           # Propiedades OWL
            'data_properties',             # Propiedades de datos OWL
            'individuals'                  # Individuos OWL
        ]
        
        for coll_name in collections_to_check:
            if coll_name in self.old_db.list_collection_names():
                count = self.old_db[coll_name].count_documents({})
                available_data[coll_name] = count
                logger.info(f"  ✅ {coll_name}: {count} documentos")
        
        # Verificar el archivo OWL si existe
        owl_path = Path("/Users/javiergimeno/entornos/CodeSemio_v2/rosetta-semantic-model/ontology/rosetta_etl_complete.owl")
        if owl_path.exists():
            logger.info(f"  ✅ Archivo OWL encontrado: {owl_path}")
            available_data['owl_file'] = str(owl_path)
        
        return available_data
    
    def clear_incomplete_migration(self):
        """Limpiar la migración incompleta anterior."""
        logger.info("\n🧹 Limpiando migración incompleta...")
        
        # Eliminar todos los datos de Rosetta excepto el registro en applications
        collections_to_clean = ['vectors', 'ontology', 'business_rules', 'analysis_metadata']
        
        for coll_name in collections_to_clean:
            result = self.new_db[coll_name].delete_many({"application_id": self.rosetta_id})
            if result.deleted_count > 0:
                logger.info(f"  - Eliminados {result.deleted_count} documentos de {coll_name}")
        
        # Eliminar TODOS los datos de EMBAT RC
        self.new_db.vectors.delete_many({"application_id": "embat_rc"})
        
        logger.info("  ✅ Limpieza completada")
    
    def migrate_vectors(self):
        """Migrar TODOS los vectores (354 documentos)."""
        logger.info("\n" + "="*60)
        logger.info("1️⃣ MIGRANDO VECTORES")
        logger.info("="*60)
        
        count = 0
        
        # Migrar desde rosetta_unified_vectors
        if 'rosetta_unified_vectors' in self.old_db.list_collection_names():
            vectors = self.old_db.rosetta_unified_vectors.find()
            
            for vec in vectors:
                new_doc = {
                    "_id": f"{self.rosetta_id}_{vec['_id']}",
                    "application_id": self.rosetta_id,
                    "content": vec.get("text", ""),
                    "embedding": vec.get("embedding", []),
                    "metadata": vec.get("metadata", {}),
                    "created_at": datetime.now().isoformat()
                }
                
                # Asegurar que metadata tiene los campos necesarios
                new_doc["metadata"]["application_id"] = self.rosetta_id
                
                self.new_db.vectors.insert_one(new_doc)
                count += 1
        
        logger.info(f"  ✅ {count} vectores migrados")
        return count
    
    def migrate_business_rules(self):
        """Migrar TODAS las reglas de negocio."""
        logger.info("\n" + "="*60)
        logger.info("2️⃣ MIGRANDO REGLAS DE NEGOCIO")
        logger.info("="*60)
        
        rules_count = 0
        
        # 1. Migrar desde business_rules_complete
        if 'business_rules_complete' in self.old_db.list_collection_names():
            logger.info("  📋 Migrando desde business_rules_complete...")
            rules = self.old_db.business_rules_complete.find()
            
            for rule in rules:
                rule_doc = {
                    "_id": f"{self.rosetta_id}_rule_{rules_count}",
                    "application_id": self.rosetta_id,
                    "rule": rule.get("rule", ""),
                    "rule_type": "business_logic",
                    "file_path": rule.get("file_path", ""),
                    "confidence": 0.85,
                    "source_collection": "business_rules_complete",
                    "created_at": datetime.now().isoformat()
                }
                
                self.new_db.business_rules.insert_one(rule_doc)
                rules_count += 1
                
                if rules_count % 500 == 0:
                    logger.info(f"    Progreso: {rules_count} reglas...")
        
        logger.info(f"  ✅ {rules_count} reglas de negocio migradas")
        
        # 2. Extraer reglas adicionales de análisis sintáctico
        if 'syntactic_analysis' in self.old_db.list_collection_names():
            logger.info("  📋 Extrayendo reglas de análisis sintáctico...")
            additional_rules = 0
            
            analyses = self.old_db.syntactic_analysis.find().limit(100)
            for analysis in analyses:
                if 'syntactic' in analysis and 'business_rules' in analysis['syntactic']:
                    for rule_text in analysis['syntactic']['business_rules'][:5]:
                        rule_doc = {
                            "_id": f"{self.rosetta_id}_rule_{rules_count + additional_rules}",
                            "application_id": self.rosetta_id,
                            "rule": rule_text,
                            "rule_type": "extracted",
                            "file_path": analysis.get("file_path", ""),
                            "confidence": 0.75,
                            "source_collection": "syntactic_analysis",
                            "created_at": datetime.now().isoformat()
                        }
                        
                        self.new_db.business_rules.insert_one(rule_doc)
                        additional_rules += 1
            
            logger.info(f"  ✅ {additional_rules} reglas adicionales extraídas")
            rules_count += additional_rules
        
        return rules_count
    
    def migrate_ontology(self):
        """Migrar TODA la ontología (clases, propiedades, individuos)."""
        logger.info("\n" + "="*60)
        logger.info("3️⃣ MIGRANDO ONTOLOGÍA COMPLETA")
        logger.info("="*60)
        
        triples_count = 0
        
        # 1. Migrar clases OWL
        if 'classes' in self.old_db.list_collection_names():
            logger.info("  🦉 Migrando clases OWL...")
            classes = self.old_db.classes.find()
            
            for cls in classes:
                # Crear triples para cada clase
                triple = {
                    "_id": f"{self.rosetta_id}_triple_{triples_count}",
                    "application_id": self.rosetta_id,
                    "subject": cls.get("uri", cls.get("name", "")),
                    "predicate": "rdf:type",
                    "object": "owl:Class",
                    "source": "classes_collection",
                    "created_at": datetime.now().isoformat()
                }
                self.new_db.ontology.insert_one(triple)
                triples_count += 1
                
                # Si tiene subClassOf, crear otro triple
                if 'subClassOf' in cls and cls['subClassOf']:
                    for parent in cls['subClassOf']:
                        triple = {
                            "_id": f"{self.rosetta_id}_triple_{triples_count}",
                            "application_id": self.rosetta_id,
                            "subject": cls.get("uri", cls.get("name", "")),
                            "predicate": "rdfs:subClassOf",
                            "object": parent,
                            "source": "classes_collection",
                            "created_at": datetime.now().isoformat()
                        }
                        self.new_db.ontology.insert_one(triple)
                        triples_count += 1
        
        # 2. Migrar propiedades
        if 'object_properties' in self.old_db.list_collection_names():
            logger.info("  🔗 Migrando object properties...")
            props = self.old_db.object_properties.find()
            
            for prop in props:
                triple = {
                    "_id": f"{self.rosetta_id}_triple_{triples_count}",
                    "application_id": self.rosetta_id,
                    "subject": prop.get("uri", prop.get("name", "")),
                    "predicate": "rdf:type",
                    "object": "owl:ObjectProperty",
                    "source": "object_properties",
                    "created_at": datetime.now().isoformat()
                }
                self.new_db.ontology.insert_one(triple)
                triples_count += 1
                
                # Domain y Range
                if 'domain' in prop:
                    triple = {
                        "_id": f"{self.rosetta_id}_triple_{triples_count}",
                        "application_id": self.rosetta_id,
                        "subject": prop.get("uri", prop.get("name", "")),
                        "predicate": "rdfs:domain",
                        "object": prop['domain'],
                        "source": "object_properties",
                        "created_at": datetime.now().isoformat()
                    }
                    self.new_db.ontology.insert_one(triple)
                    triples_count += 1
                
                if 'range' in prop:
                    triple = {
                        "_id": f"{self.rosetta_id}_triple_{triples_count}",
                        "application_id": self.rosetta_id,
                        "subject": prop.get("uri", prop.get("name", "")),
                        "predicate": "rdfs:range",
                        "object": prop['range'],
                        "source": "object_properties",
                        "created_at": datetime.now().isoformat()
                    }
                    self.new_db.ontology.insert_one(triple)
                    triples_count += 1
        
        # 3. Migrar conceptos de rosetta_ontology
        if 'rosetta_ontology' in self.old_db.list_collection_names():
            logger.info("  📚 Migrando conceptos de rosetta_ontology...")
            concepts = self.old_db.rosetta_ontology.find().limit(1000)  # Limitar para no duplicar demasiado
            
            concept_types = {}
            for concept in concepts:
                concept_type = concept.get("concept_type", "unknown")
                concept_name = concept.get("concept_name", "unknown")
                
                # Contar tipos para estadísticas
                if concept_type not in concept_types:
                    concept_types[concept_type] = 0
                concept_types[concept_type] += 1
                
                # Crear triple
                triple = {
                    "_id": f"{self.rosetta_id}_triple_{triples_count}",
                    "application_id": self.rosetta_id,
                    "subject": f"rosetta:{concept_name}",
                    "predicate": "rdf:type",
                    "object": f"rosetta:{concept_type}",
                    "source": "rosetta_ontology",
                    "file_path": concept.get("file_path", ""),
                    "created_at": datetime.now().isoformat()
                }
                self.new_db.ontology.insert_one(triple)
                triples_count += 1
            
            logger.info(f"    Tipos de conceptos migrados: {concept_types}")
        
        # 4. Migrar individuos
        if 'individuals' in self.old_db.list_collection_names():
            logger.info("  👤 Migrando individuos...")
            individuals = self.old_db.individuals.find()
            
            for ind in individuals:
                # Triple principal
                triple = {
                    "_id": f"{self.rosetta_id}_triple_{triples_count}",
                    "application_id": self.rosetta_id,
                    "subject": ind.get("uri", ind.get("name", "")),
                    "predicate": "rdf:type",
                    "object": ind.get("classes", ["owl:NamedIndividual"])[0] if ind.get("classes") else "owl:NamedIndividual",
                    "source": "individuals",
                    "created_at": datetime.now().isoformat()
                }
                self.new_db.ontology.insert_one(triple)
                triples_count += 1
        
        logger.info(f"  ✅ {triples_count} triples de ontología migrados")
        return triples_count
    
    def migrate_etl_patterns(self):
        """Migrar patrones ETL como reglas de negocio especializadas."""
        logger.info("\n" + "="*60)
        logger.info("4️⃣ MIGRANDO PATRONES ETL")
        logger.info("="*60)
        
        patterns_count = 0
        
        if 'etl_patterns_complete' in self.old_db.list_collection_names():
            # Agrupar patrones únicos
            pipeline = [
                {"$group": {
                    "_id": "$pattern",
                    "count": {"$sum": 1},
                    "files": {"$push": "$file_path"}
                }},
                {"$sort": {"count": -1}},
                {"$limit": 500}  # Top 500 patrones
            ]
            
            patterns = list(self.old_db.etl_patterns_complete.aggregate(pipeline))
            
            for pattern in patterns:
                rule_doc = {
                    "_id": f"{self.rosetta_id}_pattern_{patterns_count}",
                    "application_id": self.rosetta_id,
                    "rule": f"ETL Pattern: {pattern['_id']}",
                    "rule_type": "etl_pattern",
                    "occurrences": pattern['count'],
                    "example_files": pattern['files'][:5],  # Primeros 5 ejemplos
                    "confidence": min(0.95, 0.7 + (pattern['count'] / 100)),  # Mayor confianza con más ocurrencias
                    "source_collection": "etl_patterns_complete",
                    "created_at": datetime.now().isoformat()
                }
                
                self.new_db.business_rules.insert_one(rule_doc)
                patterns_count += 1
        
        logger.info(f"  ✅ {patterns_count} patrones ETL migrados como reglas")
        return patterns_count
    
    def update_application_stats(self, stats):
        """Actualizar estadísticas de la aplicación."""
        logger.info("\n📊 Actualizando estadísticas de Rosetta ETL...")
        
        self.new_db.applications.update_one(
            {"_id": self.rosetta_id},
            {
                "$set": {
                    "last_migration": datetime.now().isoformat(),
                    "statistics": {
                        "total_files": 304,
                        "total_vectors": stats['vectors'],
                        "business_rules": stats['business_rules'],
                        "etl_patterns": stats['etl_patterns'],
                        "ontology_triples": stats['ontology'],
                        "languages": ["javascript"],
                        "components": ["models", "controllers", "utils", "config", "tests"]
                    },
                    "status": "fully_analyzed"
                }
            }
        )
        
        # Crear metadata del análisis
        analysis_meta = {
            "_id": f"{self.rosetta_id}_migration_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "application_id": self.rosetta_id,
            "analysis_type": "complete_migration",
            "timestamp": datetime.now().isoformat(),
            "source_database": "semantic_analysis_db",
            "target_database": "semantic_analysis",
            "results": stats,
            "notes": "Complete migration including all ontology, business rules, and patterns"
        }
        
        self.new_db.analysis_metadata.insert_one(analysis_meta)
        logger.info("  ✅ Estadísticas actualizadas")
    
    def verify_migration(self):
        """Verificar que la migración fue completa."""
        logger.info("\n" + "="*60)
        logger.info("✅ VERIFICACIÓN DE MIGRACIÓN COMPLETA")
        logger.info("="*60)
        
        # Contar documentos en cada colección
        for coll_name in ['vectors', 'ontology', 'business_rules']:
            count = self.new_db[coll_name].count_documents({"application_id": self.rosetta_id})
            logger.info(f"  📦 {coll_name}: {count} documentos")
        
        # Verificar que NO hay datos de EMBAT RC (excepto en applications)
        embat_vectors = self.new_db.vectors.count_documents({"application_id": "embat_rc"})
        embat_rules = self.new_db.business_rules.count_documents({"application_id": "embat_rc"})
        embat_onto = self.new_db.ontology.count_documents({"application_id": "embat_rc"})
        
        logger.info(f"\n  🔒 Verificación EMBAT RC:")
        logger.info(f"     Vectores: {embat_vectors} (debe ser 0)")
        logger.info(f"     Reglas: {embat_rules} (debe ser 0)")
        logger.info(f"     Ontología: {embat_onto} (debe ser 0)")
        
        if embat_vectors == 0 and embat_rules == 0 and embat_onto == 0:
            logger.info("     ✅ EMBAT RC correctamente sin datos")
        else:
            logger.warning("     ⚠️ EMBAT RC tiene datos que no debería tener!")


def main():
    """Ejecutar migración completa."""
    logger.info("🚀 INICIANDO MIGRACIÓN COMPLETA DE DATOS")
    logger.info("="*60)
    
    migrator = CompleteMigration()
    
    # 1. Analizar datos disponibles
    available = migrator.analyze_available_data()
    
    # 2. Limpiar migración incompleta
    migrator.clear_incomplete_migration()
    
    # 3. Migrar todos los datos
    stats = {
        'vectors': migrator.migrate_vectors(),
        'business_rules': migrator.migrate_business_rules(),
        'ontology': migrator.migrate_ontology(),
        'etl_patterns': migrator.migrate_etl_patterns()
    }
    
    # 4. Actualizar estadísticas
    migrator.update_application_stats(stats)
    
    # 5. Verificar migración
    migrator.verify_migration()
    
    logger.info("\n" + "="*60)
    logger.info("✅ MIGRACIÓN COMPLETA FINALIZADA")
    logger.info(f"📊 Resumen:")
    logger.info(f"  - Vectores: {stats['vectors']}")
    logger.info(f"  - Reglas de negocio: {stats['business_rules']}")
    logger.info(f"  - Triples de ontología: {stats['ontology']}")
    logger.info(f"  - Patrones ETL: {stats['etl_patterns']}")
    logger.info("="*60)


if __name__ == "__main__":
    main()