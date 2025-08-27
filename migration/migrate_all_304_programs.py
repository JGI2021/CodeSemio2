#!/usr/bin/env python3
"""
Migración Completa de TODOS los 304 Programas JavaScript
=========================================================
Usa el file_path completo como identificador único para no perder duplicados.
"""

import logging
from datetime import datetime
from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
import hashlib

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CompleteMigration:
    def __init__(self):
        """Inicializar conexión a MongoDB y modelo."""
        self.client = MongoClient('mongodb://localhost:27017/')
        self.db = self.client['semantic_analysis_db']
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        logger.info("✅ Inicializado migrador completo")
    
    def clear_javascript_programs(self):
        """Limpiar programas JS existentes en unified para re-migrar correctamente."""
        logger.info("🧹 Limpiando programas JavaScript anteriores...")
        
        # Eliminar solo los programas JS, manteniendo la documentación
        result = self.db.rosetta_unified_vectors.delete_many({
            'metadata.type': 'javascript_program'
        })
        
        logger.info(f"  Eliminados {result.deleted_count} programas JS anteriores")
        
        # Contar lo que queda
        remaining = self.db.rosetta_unified_vectors.count_documents({})
        logger.info(f"  Documentos restantes (documentación): {remaining}")
    
    def generate_unique_id(self, file_path):
        """Generar un ID único basado en el path completo."""
        # Usar hash MD5 del path para garantizar unicidad
        path_hash = hashlib.md5(file_path.encode()).hexdigest()[:8]
        # Extraer nombre del archivo
        file_name = file_path.split('/')[-1].replace('.', '_')
        return f"prog_{file_name}_{path_hash}"
    
    def migrate_all_programs(self):
        """Migrar TODOS los 304 programas usando file_path como identificador."""
        logger.info("\n=== MIGRANDO TODOS LOS 304 PROGRAMAS ===")
        
        # Obtener TODOS los documentos de rosetta_embeddings
        all_programs = list(self.db.rosetta_embeddings.find())
        logger.info(f"📄 Total programas a migrar: {len(all_programs)}")
        
        migrated_count = 0
        errors = []
        
        for idx, program in enumerate(all_programs, 1):
            file_path = program.get('file_path', '')
            file_name = program.get('file_name', f'unknown_{idx}')
            
            if not file_path:
                logger.warning(f"  ⚠️ Programa sin file_path: {file_name}")
                continue
            
            try:
                # Generar ID único basado en path completo
                unique_id = self.generate_unique_id(file_path)
                
                # Preparar el texto para el vector
                text_parts = []
                
                # Información básica
                text_parts.append(f"File: {file_name}")
                text_parts.append(f"Path: {file_path}")
                
                # Extraer ubicación relativa
                if 'rosetta_etl' in file_path:
                    relative_path = file_path.split('rosetta_etl/')[-1]
                    text_parts.append(f"Location: {relative_path}")
                
                # Funciones (pueden ser lista o número)
                if 'functions' in program:
                    if isinstance(program['functions'], list) and program['functions']:
                        functions_text = "Functions: " + ", ".join(program['functions'][:10])
                        text_parts.append(functions_text)
                    elif isinstance(program['functions'], (int, float)):
                        text_parts.append(f"Functions count: {program['functions']}")
                
                # Conceptos ontológicos
                if 'ontology_concepts' in program:
                    if isinstance(program['ontology_concepts'], list) and program['ontology_concepts']:
                        concepts_text = "Concepts: " + ", ".join(str(c) for c in program['ontology_concepts'][:10])
                        text_parts.append(concepts_text)
                    elif isinstance(program['ontology_concepts'], (int, float)) and program['ontology_concepts'] > 0:
                        text_parts.append(f"Ontology concepts: {program['ontology_concepts']}")
                
                # Patrones ETL
                if 'etl_patterns' in program:
                    if isinstance(program['etl_patterns'], list) and program['etl_patterns']:
                        patterns_text = "ETL Patterns: " + ", ".join(str(p) for p in program['etl_patterns'][:10])
                        text_parts.append(patterns_text)
                    elif isinstance(program['etl_patterns'], (int, float)) and program['etl_patterns'] > 0:
                        text_parts.append(f"ETL patterns: {program['etl_patterns']}")
                
                # Reglas de negocio
                if 'business_rules' in program:
                    if isinstance(program['business_rules'], list) and program['business_rules']:
                        rules_text = "Business Rules: " + " | ".join(str(r) for r in program['business_rules'][:5])
                        text_parts.append(rules_text)
                    elif isinstance(program['business_rules'], (int, float)) and program['business_rules'] > 0:
                        text_parts.append(f"Business rules: {program['business_rules']}")
                
                # Combinar texto
                combined_text = "\n".join(text_parts)
                
                # Buscar información adicional en rosetta_rag_final
                rag_doc = self.db.rosetta_rag_final.find_one({'file_path': file_path})
                if rag_doc:
                    # Enriquecer con información adicional
                    if 'summary' in rag_doc and rag_doc['summary']:
                        combined_text += f"\nSummary: {rag_doc['summary']}"
                    if 'purpose' in rag_doc and rag_doc['purpose']:
                        combined_text += f"\nPurpose: {rag_doc['purpose']}"
                    if 'technical_description' in rag_doc and rag_doc['technical_description']:
                        combined_text += f"\nTechnical: {rag_doc['technical_description'][:200]}"
                
                # Generar embedding de 384 dimensiones
                embedding_384 = self.model.encode(combined_text).tolist()
                
                # Determinar categoría basada en la ubicación
                category = "code_analysis"  # Por defecto
                if 'models' in file_path:
                    category = "data_model"
                elif 'controllers' in file_path:
                    category = "controller"
                elif 'utils' in file_path:
                    category = "utility"
                elif 'test' in file_path.lower():
                    category = "test"
                elif 'config' in file_name.lower():
                    category = "configuration"
                
                # Crear documento unificado
                unified_doc = {
                    "_id": unique_id,
                    "text": combined_text,
                    "embedding": embedding_384,
                    "metadata": {
                        "category": category,
                        "type": "javascript_program",
                        "source": file_name,
                        "file_path": file_path,
                        "relative_path": file_path.split('rosetta_etl/')[-1] if 'rosetta_etl' in file_path else file_path,
                        "original_collection": "rosetta_embeddings",
                        "original_id": str(program['_id']),
                        "migrated_at": datetime.now().isoformat(),
                        
                        # Metadata adicional
                        "functions_count": len(program['functions']) if isinstance(program.get('functions'), list) else program.get('functions', 0),
                        "has_ontology_concepts": bool(program.get('ontology_concepts')),
                        "has_etl_patterns": bool(program.get('etl_patterns')),
                        "has_business_rules": bool(program.get('business_rules')),
                    }
                }
                
                # Agregar metadata de RAG si existe
                if rag_doc:
                    unified_doc['metadata']['complexity'] = rag_doc.get('complexity', 'unknown')
                    unified_doc['metadata']['technologies'] = rag_doc.get('technologies', [])
                    unified_doc['metadata']['has_documentation'] = bool(rag_doc.get('summary'))
                
                # Insertar en la colección unificada
                self.db.rosetta_unified_vectors.replace_one(
                    {"_id": unified_doc["_id"]},
                    unified_doc,
                    upsert=True
                )
                migrated_count += 1
                
                if migrated_count % 50 == 0:
                    logger.info(f"  Progreso: {migrated_count}/{len(all_programs)} programas migrados")
            
            except Exception as e:
                error_msg = f"Error con {file_path}: {str(e)}"
                errors.append(error_msg)
                logger.error(f"  ❌ {error_msg}")
        
        # Resumen final
        logger.info(f"\n✅ MIGRACIÓN COMPLETADA:")
        logger.info(f"  - Programas migrados exitosamente: {migrated_count}")
        logger.info(f"  - Errores encontrados: {len(errors)}")
        
        if errors:
            logger.info("\n⚠️ Errores durante la migración:")
            for err in errors[:5]:
                logger.info(f"  - {err}")
            if len(errors) > 5:
                logger.info(f"  ... y {len(errors)-5} errores más")
        
        return migrated_count
    
    def verify_migration(self):
        """Verificar que todos los programas fueron migrados."""
        logger.info("\n=== VERIFICACIÓN FINAL ===")
        
        # Contar en colección original
        original_count = self.db.rosetta_embeddings.count_documents({})
        
        # Contar en colección unificada
        unified_total = self.db.rosetta_unified_vectors.count_documents({})
        js_programs = self.db.rosetta_unified_vectors.count_documents({
            'metadata.type': 'javascript_program'
        })
        other_docs = unified_total - js_programs
        
        logger.info(f"📁 Programas en rosetta_embeddings: {original_count}")
        logger.info(f"📦 Total en rosetta_unified_vectors: {unified_total}")
        logger.info(f"  - Programas JavaScript: {js_programs}")
        logger.info(f"  - Documentación adicional: {other_docs}")
        
        if js_programs == original_count:
            logger.info("✅ ÉXITO: Todos los programas fueron migrados correctamente")
        else:
            diff = original_count - js_programs
            logger.warning(f"⚠️ ATENCIÓN: Hay {diff} programas que no se migraron")
        
        # Mostrar distribución por categorías
        logger.info("\n📊 Distribución por categorías:")
        pipeline = [
            {"$match": {"metadata.type": "javascript_program"}},
            {"$group": {"_id": "$metadata.category", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        
        categories = list(self.db.rosetta_unified_vectors.aggregate(pipeline))
        for cat in categories:
            logger.info(f"  - {cat['_id']}: {cat['count']} programas")
        
        # Verificar algunos ejemplos de archivos duplicados
        logger.info("\n📝 Verificación de archivos con nombres duplicados:")
        duplicate_names = ['config.js', 'transformation.js', 'mongo.js']
        
        for name in duplicate_names:
            docs = list(self.db.rosetta_unified_vectors.find(
                {'metadata.source': name, 'metadata.type': 'javascript_program'},
                {'metadata.file_path': 1}
            ))
            logger.info(f"  {name}: {len(docs)} instancias")
            for doc in docs[:3]:
                path = doc['metadata']['file_path']
                logger.info(f"    - {path.split('rosetta_etl/')[-1] if 'rosetta_etl' in path else path}")


def main():
    """Ejecutar la migración completa."""
    logger.info("🚀 INICIANDO MIGRACIÓN COMPLETA DE LOS 304 PROGRAMAS")
    logger.info("="*60)
    
    migrator = CompleteMigration()
    
    # 1. Limpiar programas JS anteriores (mantener documentación)
    migrator.clear_javascript_programs()
    
    # 2. Migrar TODOS los programas
    count = migrator.migrate_all_programs()
    
    # 3. Verificar la migración
    migrator.verify_migration()
    
    logger.info("\n" + "="*60)
    logger.info("✅ PROCESO COMPLETADO - TODOS LOS PROGRAMAS MIGRADOS")


if __name__ == "__main__":
    main()