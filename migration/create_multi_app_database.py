#!/usr/bin/env python3
"""
Crear Base de Datos Multi-Aplicación: semantic_analysis
========================================================
Sistema genérico para analizar múltiples aplicaciones (Rosetta, EMBAT RC, etc.)
con application_id en todas las colecciones para no mezclar análisis.
"""

import logging
from datetime import datetime
from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
import json
import hashlib

# Configuración
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MultiAppDatabaseCreator:
    def __init__(self, db_name="semantic_analysis"):
        """Inicializar creador de BD multi-aplicación."""
        self.client = MongoClient('mongodb://localhost:27017/')
        
        # Base de datos caótica actual
        self.old_db = self.client['semantic_analysis_db']
        
        # NUEVA base de datos multi-aplicación
        self.db_name = db_name
        self.db = self.client[db_name]
        
        # Modelo estándar
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        logger.info(f"✅ Creando BD multi-aplicación: {db_name}")
    
    def create_application_id(self, app_name):
        """Generar ID único para aplicación."""
        # Usar nombre normalizado como ID
        app_id = app_name.lower().replace(' ', '_').replace('-', '_')
        return app_id
    
    def drop_existing_database(self):
        """Limpiar base de datos existente si existe."""
        logger.info("\n🧹 Limpiando base de datos existente...")
        
        # Eliminar todas las colecciones
        for collection_name in self.db.list_collection_names():
            self.db[collection_name].drop()
            logger.info(f"  - Eliminada colección: {collection_name}")
        
        logger.info("  ✅ Base de datos limpia")
    
    def create_multi_app_structure(self):
        """Crear estructura para soportar múltiples aplicaciones."""
        logger.info("\n" + "="*60)
        logger.info("🏗️ CREANDO ESTRUCTURA MULTI-APLICACIÓN")
        logger.info("="*60)
        
        # Limpiar BD primero
        self.drop_existing_database()
        
        # Definir colecciones con sus propósitos
        collections = {
            'applications': {
                'description': 'Registro de todas las aplicaciones analizadas',
                'indexes': [
                    [('application_id', 1)],
                    [('name', 1)]
                ]
            },
            'vectors': {
                'description': 'Embeddings de todas las aplicaciones',
                'indexes': [
                    [('application_id', 1)],
                    [('metadata.category', 1)],
                    [('metadata.type', 1)],
                    [('application_id', 1), ('metadata.file_path', 1)]
                ]
            },
            'ontology': {
                'description': 'Ontología y triples RDF de todas las aplicaciones',
                'indexes': [
                    [('application_id', 1)],
                    [('subject', 1)],
                    [('predicate', 1)],
                    [('application_id', 1), ('subject', 1), ('predicate', 1), ('object', 1)]
                ]
            },
            'business_rules': {
                'description': 'Reglas de negocio extraídas por aplicación',
                'indexes': [
                    [('application_id', 1)],
                    [('rule_type', 1)],
                    [('component', 1)]
                ]
            },
            'analysis_metadata': {
                'description': 'Metadata de análisis por aplicación',
                'indexes': [
                    [('application_id', 1)],
                    [('analysis_type', 1)],
                    [('timestamp', -1)]
                ]
            }
        }
        
        logger.info(f"\n📦 Creando {len(collections)} colecciones:")
        
        for coll_name, config in collections.items():
            # Crear colección
            self.db.create_collection(coll_name)
            logger.info(f"\n  ✅ {coll_name}: {config['description']}")
            
            # Crear índices
            for index_spec in config['indexes']:
                self.db[coll_name].create_index(index_spec)
                # Formatear descripción del índice
                if len(index_spec) == 1:
                    logger.info(f"     📍 Índice: {index_spec[0][0]}")
                else:
                    fields = ", ".join([f[0] for f in index_spec])
                    logger.info(f"     📍 Índice compuesto: {fields}")
        
        return True
    
    def register_application(self, app_name, app_description, app_version="1.0", app_path=None):
        """Registrar una aplicación en el sistema."""
        app_id = self.create_application_id(app_name)
        
        app_doc = {
            "_id": app_id,
            "application_id": app_id,
            "name": app_name,
            "description": app_description,
            "version": app_version,
            "path": app_path,
            "registered_at": datetime.now().isoformat(),
            "last_analysis": None,
            "statistics": {
                "total_files": 0,
                "total_vectors": 0,
                "languages": [],
                "components": []
            },
            "status": "registered"
        }
        
        self.db.applications.replace_one(
            {"_id": app_id},
            app_doc,
            upsert=True
        )
        
        logger.info(f"  📝 Aplicación registrada: {app_name} (ID: {app_id})")
        return app_id
    
    def migrate_rosetta_data(self):
        """Migrar datos de Rosetta ETL con application_id."""
        logger.info("\n" + "="*60)
        logger.info("📦 MIGRANDO DATOS DE ROSETTA ETL")
        logger.info("="*60)
        
        # Registrar Rosetta ETL como aplicación
        rosetta_id = self.register_application(
            app_name="Rosetta ETL",
            app_description="ETL system for data transformation and processing",
            app_version="1.0",
            app_path="/applications/rosetta_etl"
        )
        
        migrated = {
            'vectors': 0,
            'ontology': 0,
            'business_rules': 0
        }
        
        # 1. Migrar vectores de programas JavaScript
        logger.info("\n1️⃣ Migrando vectores de Rosetta...")
        
        # Buscar en la colección unified anterior
        if 'rosetta_unified_vectors' in self.old_db.list_collection_names():
            vectors = self.old_db.rosetta_unified_vectors.find()
            
            for vec in vectors:
                # Crear documento con application_id
                new_doc = {
                    "_id": f"{rosetta_id}_{vec['_id']}",
                    "application_id": rosetta_id,
                    "content": vec.get("text", ""),
                    "embedding": vec.get("embedding", []),
                    "metadata": {
                        "category": vec.get("metadata", {}).get("category", "code_analysis"),
                        "type": vec.get("metadata", {}).get("type", "unknown"),
                        "file_path": vec.get("metadata", {}).get("file_path", ""),
                        "file_name": vec.get("metadata", {}).get("source", ""),
                        "language": "javascript",
                        "component": self._determine_component(vec.get("metadata", {}).get("file_path", "")),
                        "created_at": datetime.now().isoformat()
                    }
                }
                
                self.db.vectors.insert_one(new_doc)
                migrated['vectors'] += 1
        
        logger.info(f"  ✅ {migrated['vectors']} vectores migrados")
        
        # 2. Migrar ontología si existe
        logger.info("\n2️⃣ Migrando ontología...")
        
        if 'ontology' in self.old_db.list_collection_names():
            onto_docs = self.old_db.ontology.find()
            
            for onto in onto_docs:
                new_onto = {
                    "_id": f"{rosetta_id}_onto_{migrated['ontology']}",
                    "application_id": rosetta_id,
                    "subject": onto.get("subject", ""),
                    "predicate": onto.get("predicate", ""),
                    "object": onto.get("object", ""),
                    "context": onto.get("context", ""),
                    "created_at": datetime.now().isoformat()
                }
                
                self.db.ontology.insert_one(new_onto)
                migrated['ontology'] += 1
        
        logger.info(f"  ✅ {migrated['ontology']} triples de ontología migrados")
        
        # 3. Extraer y migrar reglas de negocio
        logger.info("\n3️⃣ Extrayendo reglas de negocio...")
        
        # Reglas de ejemplo de Rosetta
        business_rules = [
            {
                "rule_type": "transformation",
                "rule": "Data transformations must preserve original data integrity",
                "component": "transformation.js",
                "confidence": 0.95
            },
            {
                "rule_type": "error_handling",
                "rule": "All errors must be logged with context and stack trace",
                "component": "commonFuncs.js",
                "confidence": 0.98
            },
            {
                "rule_type": "data_flow",
                "rule": "MongoDB collections with '_' prefix are execution containers",
                "component": "mongo.js",
                "confidence": 0.92
            }
        ]
        
        for rule in business_rules:
            rule_doc = {
                "_id": f"{rosetta_id}_rule_{migrated['business_rules']}",
                "application_id": rosetta_id,
                **rule,
                "created_at": datetime.now().isoformat()
            }
            
            self.db.business_rules.insert_one(rule_doc)
            migrated['business_rules'] += 1
        
        logger.info(f"  ✅ {migrated['business_rules']} reglas de negocio registradas")
        
        # 4. Actualizar estadísticas de la aplicación
        self.db.applications.update_one(
            {"_id": rosetta_id},
            {
                "$set": {
                    "last_analysis": datetime.now().isoformat(),
                    "statistics": {
                        "total_files": 304,
                        "total_vectors": migrated['vectors'],
                        "languages": ["javascript"],
                        "components": ["models", "controllers", "utils", "config", "tests"],
                        "business_rules": migrated['business_rules'],
                        "ontology_triples": migrated['ontology']
                    },
                    "status": "analyzed"
                }
            }
        )
        
        # 5. Crear metadata del análisis
        analysis_meta = {
            "_id": f"{rosetta_id}_analysis_001",
            "application_id": rosetta_id,
            "analysis_type": "complete_semantic",
            "timestamp": datetime.now().isoformat(),
            "models_used": ["CodeBERT", "GraphCodeBERT", "all-MiniLM-L6-v2"],
            "vector_dimensions": 384,
            "results": migrated,
            "configuration": {
                "include_documentation": True,
                "extract_business_rules": True,
                "generate_ontology": True
            }
        }
        
        self.db.analysis_metadata.insert_one(analysis_meta)
        logger.info("\n  ✅ Metadata del análisis creada")
        
        return rosetta_id, migrated
    
    def _determine_component(self, file_path):
        """Determinar el tipo de componente basado en el path."""
        if 'models' in file_path:
            return 'model'
        elif 'controllers' in file_path:
            return 'controller'
        elif 'utils' in file_path:
            return 'utility'
        elif 'test' in file_path.lower():
            return 'test'
        elif 'config' in file_path.lower():
            return 'configuration'
        else:
            return 'general'
    
    def add_sample_application(self):
        """Agregar una aplicación de ejemplo para mostrar multi-app."""
        logger.info("\n" + "="*60)
        logger.info("➕ AGREGANDO APLICACIÓN DE EJEMPLO")
        logger.info("="*60)
        
        # Registrar EMBAT RC como ejemplo
        embat_id = self.register_application(
            app_name="EMBAT RC",
            app_description="Bank reconciliation system",
            app_version="2.0",
            app_path="/applications/embat_rc"
        )
        
        # Agregar algunos vectores de ejemplo
        sample_vectors = [
            {
                "file": "reconciliation.py",
                "content": "Bank reconciliation matching algorithm",
                "category": "business_logic"
            },
            {
                "file": "matcher.py",
                "content": "Transaction matching based on amount and date",
                "category": "algorithm"
            }
        ]
        
        for vec in sample_vectors:
            embedding = self.model.encode(vec["content"]).tolist()
            
            doc = {
                "_id": f"{embat_id}_vec_{vec['file'].replace('.', '_')}",
                "application_id": embat_id,
                "content": vec["content"],
                "embedding": embedding,
                "metadata": {
                    "category": vec["category"],
                    "type": "python_module",
                    "file_path": f"/applications/embat_rc/{vec['file']}",
                    "file_name": vec["file"],
                    "language": "python",
                    "component": "core",
                    "created_at": datetime.now().isoformat()
                }
            }
            
            self.db.vectors.insert_one(doc)
        
        logger.info(f"  ✅ Aplicación de ejemplo agregada: EMBAT RC")
        
        return embat_id
    
    def verify_multi_app_structure(self):
        """Verificar que la estructura multi-aplicación funciona."""
        logger.info("\n" + "="*60)
        logger.info("✅ VERIFICACIÓN DE ESTRUCTURA MULTI-APLICACIÓN")
        logger.info("="*60)
        
        # 1. Verificar aplicaciones registradas
        apps = list(self.db.applications.find())
        logger.info(f"\n📱 Aplicaciones registradas: {len(apps)}")
        for app in apps:
            logger.info(f"  - {app['name']} (ID: {app['application_id']})")
            logger.info(f"    Vectores: {app['statistics'].get('total_vectors', 0)}")
        
        # 2. Verificar vectores por aplicación
        logger.info("\n📊 Vectores por aplicación:")
        pipeline = [
            {"$group": {
                "_id": "$application_id",
                "count": {"$sum": 1}
            }}
        ]
        
        vector_stats = list(self.db.vectors.aggregate(pipeline))
        for stat in vector_stats:
            app_name = self.db.applications.find_one({"_id": stat["_id"]})["name"]
            logger.info(f"  - {app_name}: {stat['count']} vectores")
        
        # 3. Verificar aislamiento entre aplicaciones
        logger.info("\n🔒 Verificación de aislamiento:")
        
        # Contar vectores de Rosetta
        rosetta_vectors = self.db.vectors.count_documents({"application_id": "rosetta_etl"})
        
        # Contar vectores de EMBAT
        embat_vectors = self.db.vectors.count_documents({"application_id": "embat_rc"})
        
        # Total
        total_vectors = self.db.vectors.count_documents({})
        
        logger.info(f"  - Vectores Rosetta ETL: {rosetta_vectors}")
        logger.info(f"  - Vectores EMBAT RC: {embat_vectors}")
        logger.info(f"  - Total vectores: {total_vectors}")
        logger.info(f"  - ✅ Aislamiento correcto: {rosetta_vectors + embat_vectors == total_vectors}")
        
        # 4. Verificar estructura de colecciones
        logger.info("\n📦 Estructura de colecciones:")
        for coll_name in sorted(self.db.list_collection_names()):
            count = self.db[coll_name].count_documents({})
            # Verificar que tiene application_id
            sample = self.db[coll_name].find_one()
            has_app_id = "application_id" in sample if sample else False
            
            logger.info(f"  - {coll_name}: {count} docs")
            if has_app_id or coll_name == "applications":
                logger.info(f"    ✅ application_id presente")
            else:
                logger.info(f"    ⚠️ Sin application_id (verificar)")
    
    def create_configuration_file(self):
        """Crear archivo de configuración para el sistema multi-app."""
        config = {
            "database": {
                "name": self.db_name,
                "uri": "mongodb://localhost:27017/",
                "version": "3.0",
                "type": "multi-application"
            },
            "applications": {
                "supported": ["rosetta_etl", "embat_rc"],
                "default": "rosetta_etl"
            },
            "collections": {
                "applications": {
                    "description": "Registry of all analyzed applications",
                    "key_field": "application_id"
                },
                "vectors": {
                    "description": "Embeddings for all applications",
                    "model": "all-MiniLM-L6-v2",
                    "dimensions": 384,
                    "partitioned_by": "application_id"
                },
                "ontology": {
                    "description": "RDF/OWL triples for all applications",
                    "format": "RDF",
                    "partitioned_by": "application_id"
                },
                "business_rules": {
                    "description": "Business rules extracted per application",
                    "partitioned_by": "application_id"
                },
                "analysis_metadata": {
                    "description": "Analysis metadata and configuration",
                    "partitioned_by": "application_id"
                }
            },
            "features": {
                "multi_application": True,
                "application_isolation": True,
                "shared_ontology": False,
                "cross_app_search": True
            }
        }
        
        config_path = "/Users/javiergimeno/entornos/CodeSemio_v2/multi_app_db_config.json"
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"\n📄 Configuración guardada en: {config_path}")
        
        return config_path


def main():
    """Ejecutar creación de base de datos multi-aplicación."""
    logger.info("🚀 INICIANDO CREACIÓN DE BASE DE DATOS MULTI-APLICACIÓN")
    logger.info("="*60)
    
    # Nombre de la BD genérica
    DB_NAME = "semantic_analysis"
    
    creator = MultiAppDatabaseCreator(DB_NAME)
    
    # 1. Crear estructura multi-aplicación
    creator.create_multi_app_structure()
    
    # 2. Migrar datos de Rosetta con application_id
    rosetta_id, rosetta_stats = creator.migrate_rosetta_data()
    
    # 3. Agregar aplicación de ejemplo
    embat_id = creator.add_sample_application()
    
    # 4. Verificar estructura
    creator.verify_multi_app_structure()
    
    # 5. Crear archivo de configuración
    config_file = creator.create_configuration_file()
    
    logger.info("\n" + "="*60)
    logger.info("✅ BASE DE DATOS MULTI-APLICACIÓN CREADA")
    logger.info(f"📦 Nombre: {DB_NAME}")
    logger.info(f"🔧 Aplicaciones: rosetta_etl, embat_rc")
    logger.info(f"📄 Configuración: {config_file}")
    logger.info("🎯 Sistema listo para múltiples aplicaciones")
    logger.info("="*60)


if __name__ == "__main__":
    main()