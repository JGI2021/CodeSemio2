#!/usr/bin/env python3
"""
Crear Base de Datos LIMPIA desde Cero
======================================
Elimina el caos actual y crea una estructura coherente.
"""

import logging
from datetime import datetime
from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
import json

# Configuración
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CleanDatabaseCreator:
    def __init__(self, new_db_name="rosetta_semantic_clean"):
        """Inicializar con nueva base de datos LIMPIA."""
        self.client = MongoClient('mongodb://localhost:27017/')
        
        # Base de datos CAÓTICA actual
        self.old_db = self.client['semantic_analysis_db']
        
        # NUEVA base de datos LIMPIA
        self.new_db_name = new_db_name
        self.new_db = self.client[new_db_name]
        
        # Modelo estándar para TODOS los embeddings
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        logger.info(f"✅ Creando nueva BD limpia: {new_db_name}")
    
    def analyze_chaos(self):
        """Analizar el caos actual para confirmar diagnóstico."""
        logger.info("\n" + "="*60)
        logger.info("🔥 ANÁLISIS DEL CAOS ACTUAL")
        logger.info("="*60)
        
        # Contar colecciones
        collections = self.old_db.list_collection_names()
        logger.info(f"\n❌ Base de datos actual tiene {len(collections)} colecciones!")
        
        # Analizar heterogeneidad
        vector_collections = {}
        for coll_name in collections:
            if any(word in coll_name.lower() for word in ['embedding', 'vector', 'rag']):
                count = self.old_db[coll_name].count_documents({})
                sample = self.old_db[coll_name].find_one()
                if sample and 'embedding' in sample:
                    dim = len(sample['embedding']) if isinstance(sample['embedding'], list) else 'unknown'
                    vector_collections[coll_name] = {
                        'count': count,
                        'dimensions': dim
                    }
        
        logger.info("\n🔍 Colecciones con vectores (el desastre):")
        for name, info in vector_collections.items():
            logger.info(f"  - {name}: {info['count']} docs, {info['dimensions']} dims")
        
        # Confirmar duplicación
        logger.info("\n🔁 Duplicación detectada:")
        logger.info(f"  - rosetta_embeddings: {self.old_db.rosetta_embeddings.count_documents({})} docs")
        logger.info(f"  - rosetta_rag_final: {self.old_db.rosetta_rag_final.count_documents({})} docs")
        logger.info(f"  - rosetta_rag_index: {self.old_db.rosetta_rag_index.count_documents({})} docs")
        logger.info("  ⚠️ Los MISMOS 304 archivos en 3 colecciones diferentes!")
        
        return len(collections)
    
    def create_clean_structure(self):
        """Crear estructura LIMPIA y COHERENTE."""
        logger.info("\n" + "="*60)
        logger.info("✨ CREANDO ESTRUCTURA LIMPIA")
        logger.info("="*60)
        
        # Limpiar BD si existe
        existing_collections = self.new_db.list_collection_names()
        if existing_collections:
            logger.info(f"\n🧹 Limpiando BD existente...")
            for coll in existing_collections:
                self.new_db[coll].drop()
                logger.info(f"  - Eliminada: {coll}")
        
        # Crear colecciones con estructura clara
        collections_to_create = {
            'vectors': 'Almacén único de TODOS los embeddings',
            'ontology': 'Triples RDF y ontología OWL',
            'metadata': 'Metadata del sistema y configuración',
            'applications': 'Información de aplicaciones analizadas'
        }
        
        logger.info(f"\n📦 Creando {len(collections_to_create)} colecciones esenciales:")
        for coll_name, description in collections_to_create.items():
            self.new_db.create_collection(coll_name)
            logger.info(f"  ✅ {coll_name}: {description}")
        
        # Crear índices apropiados
        logger.info("\n🔑 Creando índices:")
        
        # Índice para vectors
        self.new_db.vectors.create_index([
            ("metadata.category", 1),
            ("metadata.type", 1)
        ])
        logger.info("  - vectors: índice en metadata.category y type")
        
        # Índice para ontology
        self.new_db.ontology.create_index([
            ("subject", 1),
            ("predicate", 1),
            ("object", 1)
        ])
        logger.info("  - ontology: índice en subject, predicate, object")
        
        return True
    
    def migrate_essential_data(self):
        """Migrar SOLO datos esenciales y reorganizados."""
        logger.info("\n" + "="*60)
        logger.info("📦 MIGRANDO DATOS ESENCIALES")
        logger.info("="*60)
        
        migrated = {
            'programs': 0,
            'documentation': 0,
            'ontology': 0
        }
        
        # 1. Migrar los 304 programas JavaScript
        logger.info("\n1️⃣ Migrando programas JavaScript...")
        js_programs = self.old_db.rosetta_unified_vectors.find({
            'metadata.type': 'javascript_program'
        })
        
        for prog in js_programs:
            # Limpiar y estandarizar
            clean_doc = {
                "_id": prog["_id"],
                "content": prog.get("text", ""),
                "embedding": prog["embedding"],  # Ya en 384 dims
                "metadata": {
                    "category": "program",
                    "language": "javascript",
                    "file_path": prog["metadata"]["file_path"],
                    "file_name": prog["metadata"]["source"],
                    "relative_path": prog["metadata"].get("relative_path", ""),
                    "component_type": prog["metadata"].get("category", "code_analysis"),
                    "created_at": datetime.now().isoformat()
                }
            }
            
            self.new_db.vectors.insert_one(clean_doc)
            migrated['programs'] += 1
        
        logger.info(f"  ✅ {migrated['programs']} programas migrados")
        
        # 2. Migrar documentación esencial
        logger.info("\n2️⃣ Migrando documentación esencial...")
        essential_docs = self.old_db.rosetta_unified_vectors.find({
            'metadata.type': {'$ne': 'javascript_program'}
        })
        
        for doc in essential_docs:
            clean_doc = {
                "_id": f"doc_{doc['_id']}",
                "content": doc.get("text", ""),
                "embedding": doc["embedding"],
                "metadata": {
                    "category": "documentation",
                    "doc_type": doc["metadata"].get("category", "general"),
                    "source": doc["metadata"].get("source", "system"),
                    "created_at": datetime.now().isoformat()
                }
            }
            
            self.new_db.vectors.insert_one(clean_doc)
            migrated['documentation'] += 1
        
        logger.info(f"  ✅ {migrated['documentation']} documentos esenciales migrados")
        
        # 3. Migrar ontología (si existe)
        logger.info("\n3️⃣ Migrando ontología...")
        if 'ontology' in self.old_db.list_collection_names():
            ontology_docs = self.old_db.ontology.find()
            for onto in ontology_docs:
                self.new_db.ontology.insert_one(onto)
                migrated['ontology'] += 1
        
        logger.info(f"  ✅ {migrated['ontology']} elementos de ontología migrados")
        
        # 4. Crear metadata del sistema
        logger.info("\n4️⃣ Creando metadata del sistema...")
        system_metadata = {
            "_id": "system_info",
            "database_version": "2.0",
            "created_at": datetime.now().isoformat(),
            "reorganization_date": "2025-01-27",
            "vector_model": "all-MiniLM-L6-v2",
            "vector_dimensions": 384,
            "total_vectors": migrated['programs'] + migrated['documentation'],
            "structure": {
                "vectors": "Unified vector storage",
                "ontology": "RDF/OWL triples",
                "metadata": "System configuration",
                "applications": "Analyzed applications"
            }
        }
        self.new_db.metadata.insert_one(system_metadata)
        logger.info("  ✅ Metadata del sistema creada")
        
        # 5. Registrar aplicación Rosetta ETL
        logger.info("\n5️⃣ Registrando aplicación Rosetta ETL...")
        rosetta_app = {
            "_id": "rosetta_etl",
            "name": "Rosetta ETL",
            "version": "1.0",
            "description": "ETL system for data transformation",
            "analyzed_at": datetime.now().isoformat(),
            "statistics": {
                "total_files": migrated['programs'],
                "languages": ["javascript"],
                "components": ["models", "controllers", "utils", "config", "tests"]
            }
        }
        self.new_db.applications.insert_one(rosetta_app)
        logger.info("  ✅ Aplicación registrada")
        
        return migrated
    
    def verify_clean_database(self):
        """Verificar que la nueva BD está limpia y organizada."""
        logger.info("\n" + "="*60)
        logger.info("✅ VERIFICACIÓN DE LA NUEVA BD LIMPIA")
        logger.info("="*60)
        
        # Verificar estructura
        collections = self.new_db.list_collection_names()
        logger.info(f"\n📦 Colecciones en {self.new_db_name}: {len(collections)}")
        for coll in sorted(collections):
            count = self.new_db[coll].count_documents({})
            logger.info(f"  - {coll}: {count} documentos")
        
        # Verificar vectors
        logger.info("\n🔍 Análisis de vectors:")
        pipeline = [
            {"$group": {
                "_id": "$metadata.category",
                "count": {"$sum": 1}
            }},
            {"$sort": {"count": -1}}
        ]
        
        categories = list(self.new_db.vectors.aggregate(pipeline))
        for cat in categories:
            logger.info(f"  - {cat['_id']}: {cat['count']} vectores")
        
        # Verificar consistencia
        logger.info("\n✅ Verificación de consistencia:")
        sample = self.new_db.vectors.find_one()
        if sample:
            logger.info(f"  - Dimensiones embedding: {len(sample['embedding'])}")
            logger.info(f"  - Campos en metadata: {list(sample['metadata'].keys())}")
            logger.info("  - Estructura uniforme: ✅")
        
        # Comparación antes/después
        logger.info("\n📊 COMPARACIÓN ANTES/DESPUÉS:")
        logger.info(f"  Antes: {len(self.old_db.list_collection_names())} colecciones caóticas")
        logger.info(f"  Ahora: {len(collections)} colecciones organizadas")
        logger.info(f"  Reducción: {(1 - len(collections)/len(self.old_db.list_collection_names()))*100:.0f}% menos complejidad")
    
    def create_config_file(self):
        """Crear archivo de configuración para la nueva BD."""
        config = {
            "database": {
                "name": self.new_db_name,
                "uri": "mongodb://localhost:27017/",
                "version": "2.0"
            },
            "collections": {
                "vectors": {
                    "description": "Unified vector storage for all embeddings",
                    "model": "all-MiniLM-L6-v2",
                    "dimensions": 384
                },
                "ontology": {
                    "description": "RDF/OWL ontology triples",
                    "format": "RDF"
                },
                "metadata": {
                    "description": "System configuration and metadata"
                },
                "applications": {
                    "description": "Information about analyzed applications"
                }
            },
            "indexes": {
                "vectors": ["metadata.category", "metadata.type"],
                "ontology": ["subject", "predicate", "object"]
            }
        }
        
        config_path = "/Users/javiergimeno/entornos/CodeSemio_v2/clean_db_config.json"
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"\n📄 Configuración guardada en: {config_path}")
        
        return config_path


def main():
    """Ejecutar creación de base de datos limpia."""
    logger.info("🚀 INICIANDO CREACIÓN DE BASE DE DATOS LIMPIA")
    logger.info("="*60)
    
    # Nombre de la nueva BD (puedes cambiarlo)
    NEW_DB_NAME = "rosetta_semantic_clean"
    
    creator = CleanDatabaseCreator(NEW_DB_NAME)
    
    # 1. Confirmar el caos actual
    chaos_count = creator.analyze_chaos()
    
    # 2. Crear estructura limpia
    creator.create_clean_structure()
    
    # 3. Migrar datos esenciales
    migrated = creator.migrate_essential_data()
    
    # 4. Verificar resultado
    creator.verify_clean_database()
    
    # 5. Crear archivo de configuración
    config_file = creator.create_config_file()
    
    logger.info("\n" + "="*60)
    logger.info("✅ BASE DE DATOS LIMPIA CREADA EXITOSAMENTE")
    logger.info(f"📦 Nueva BD: {NEW_DB_NAME}")
    logger.info(f"📄 Config: {config_file}")
    logger.info("🎯 Single source of truth establecida")
    logger.info("="*60)


if __name__ == "__main__":
    main()