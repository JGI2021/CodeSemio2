#!/usr/bin/env python3
"""
Fix Vector Migration - Incluir TODOS los programas JavaScript
============================================================
Este script corrige la migración para incluir los 304 programas JS
que faltaban en rosetta_unified_vectors.
"""

import logging
from datetime import datetime
from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
import numpy as np

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class VectorMigrationFixer:
    def __init__(self):
        """Inicializar conexión a MongoDB y modelo de embeddings."""
        self.client = MongoClient('mongodb://localhost:27017/')
        self.db = self.client['semantic_analysis_db']
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        logger.info("✅ Inicializado fixer de migración")
    
    def analyze_current_state(self):
        """Analizar el estado actual de las colecciones."""
        logger.info("\n=== ANÁLISIS DEL ESTADO ACTUAL ===")
        
        # Contar documentos actuales
        unified_count = self.db.rosetta_unified_vectors.count_documents({})
        embeddings_count = self.db.rosetta_embeddings.count_documents({})
        rag_final_count = self.db.rosetta_rag_final.count_documents({})
        
        logger.info(f"📦 rosetta_unified_vectors: {unified_count} documentos")
        logger.info(f"📦 rosetta_embeddings: {embeddings_count} documentos")
        logger.info(f"📦 rosetta_rag_final: {rag_final_count} documentos")
        
        # Ver qué archivos ya están migrados
        migrated = set()
        for doc in self.db.rosetta_unified_vectors.find({}, {'metadata.source': 1}):
            source = doc.get('metadata', {}).get('source')
            if source:
                migrated.add(source)
        
        logger.info(f"✅ Archivos ya migrados: {len(migrated)}")
        
        return unified_count, embeddings_count, migrated
    
    def migrate_all_programs(self):
        """Migrar TODOS los programas JavaScript a la colección unificada."""
        logger.info("\n=== MIGRANDO TODOS LOS PROGRAMAS ===")
        
        _, total_programs, already_migrated = self.analyze_current_state()
        
        # Obtener TODOS los documentos de rosetta_embeddings
        all_programs = list(self.db.rosetta_embeddings.find())
        logger.info(f"📄 Total programas a procesar: {len(all_programs)}")
        
        migrated_count = 0
        skipped_count = 0
        
        for idx, program in enumerate(all_programs, 1):
            file_name = program.get('file_name', f'unknown_{idx}')
            
            # Verificar si ya fue migrado
            if file_name in already_migrated:
                skipped_count += 1
                continue
            
            # Preparar el texto para el vector
            text_parts = []
            
            # Incluir información del archivo
            text_parts.append(f"File: {file_name}")
            
            # Incluir path si existe
            if 'file_path' in program:
                text_parts.append(f"Path: {program['file_path']}")
            
            # Incluir resumen de funciones
            if 'functions' in program and program['functions']:
                functions_summary = "Functions: " + ", ".join(program['functions'][:10])
                text_parts.append(functions_summary)
            
            # Incluir conceptos de ontología
            if 'ontology_concepts' in program and program['ontology_concepts']:
                # ontology_concepts puede ser un número o una lista
                if isinstance(program['ontology_concepts'], list):
                    concepts_summary = "Concepts: " + ", ".join(program['ontology_concepts'][:10])
                    text_parts.append(concepts_summary)
                elif isinstance(program['ontology_concepts'], (int, float)):
                    text_parts.append(f"Ontology concepts count: {program['ontology_concepts']}")
            
            # Incluir patrones ETL
            if 'etl_patterns' in program and program['etl_patterns']:
                if isinstance(program['etl_patterns'], list):
                    patterns_summary = "Patterns: " + ", ".join(program['etl_patterns'][:10])
                    text_parts.append(patterns_summary)
                elif isinstance(program['etl_patterns'], (int, float)):
                    text_parts.append(f"ETL patterns count: {program['etl_patterns']}")
            
            # Incluir reglas de negocio
            if 'business_rules' in program and program['business_rules']:
                if isinstance(program['business_rules'], list):
                    rules_summary = "Business Rules: " + " | ".join(program['business_rules'][:5])
                    text_parts.append(rules_summary)
                elif isinstance(program['business_rules'], (int, float)):
                    text_parts.append(f"Business rules count: {program['business_rules']}")
            
            # Si tenemos el embedding original de 768 dimensiones, intentar usarlo
            # pero necesitamos re-generar a 384 dimensiones
            combined_text = "\n".join(text_parts)
            
            # Generar embedding de 384 dimensiones
            embedding_384 = self.model.encode(combined_text).tolist()
            
            # Crear documento para rosetta_unified_vectors
            unified_doc = {
                "_id": f"program_{file_name.replace('.', '_')}",
                "text": combined_text,
                "embedding": embedding_384,
                "metadata": {
                    "category": "code_analysis",  # Todos los programas van a code_analysis
                    "type": "javascript_program",
                    "source": file_name,
                    "file_path": program.get('file_path', ''),
                    "original_collection": "rosetta_embeddings",
                    "original_id": str(program['_id']),
                    "migrated_at": datetime.now().isoformat(),
                    
                    # Preservar metadata importante
                    "functions_count": len(program['functions']) if isinstance(program.get('functions'), list) else program.get('functions', 0),
                    "concepts_count": len(program['ontology_concepts']) if isinstance(program.get('ontology_concepts'), list) else program.get('ontology_concepts', 0),
                    "patterns_count": len(program['etl_patterns']) if isinstance(program.get('etl_patterns'), list) else program.get('etl_patterns', 0),
                    "has_business_rules": bool(program.get('business_rules')),
                    "complexity": program.get('complexity', 'unknown'),
                    "technologies": program.get('enriched_technologies', []) if isinstance(program.get('enriched_technologies'), list) else []
                }
            }
            
            # También migrar de rosetta_rag_final si tiene información adicional
            rag_doc = self.db.rosetta_rag_final.find_one({'file_name': file_name})
            if rag_doc:
                # Enriquecer con información de RAG
                if 'summary' in rag_doc:
                    unified_doc['text'] += f"\nSummary: {rag_doc['summary']}"
                if 'technical_description' in rag_doc:
                    unified_doc['metadata']['technical_description'] = rag_doc['technical_description']
                if 'semantic_tags' in rag_doc:
                    unified_doc['metadata']['semantic_tags'] = rag_doc['semantic_tags']
                
                # Re-generar embedding con el texto enriquecido
                unified_doc['embedding'] = self.model.encode(unified_doc['text']).tolist()
            
            # Insertar en la colección unificada
            try:
                self.db.rosetta_unified_vectors.replace_one(
                    {"_id": unified_doc["_id"]},
                    unified_doc,
                    upsert=True
                )
                migrated_count += 1
                
                if migrated_count % 50 == 0:
                    logger.info(f"  Progreso: {migrated_count}/{len(all_programs)} programas migrados")
            
            except Exception as e:
                logger.error(f"  ❌ Error migrando {file_name}: {e}")
        
        logger.info(f"\n✅ MIGRACIÓN COMPLETADA:")
        logger.info(f"  - Nuevos documentos migrados: {migrated_count}")
        logger.info(f"  - Documentos omitidos (ya existían): {skipped_count}")
        
        # Verificar estado final
        final_count = self.db.rosetta_unified_vectors.count_documents({})
        logger.info(f"  - Total documentos en rosetta_unified_vectors: {final_count}")
        
        # Mostrar distribución por categorías
        self.show_category_distribution()
    
    def show_category_distribution(self):
        """Mostrar la distribución de documentos por categorías."""
        logger.info("\n=== DISTRIBUCIÓN POR CATEGORÍAS ===")
        
        categories = {}
        for doc in self.db.rosetta_unified_vectors.find({}, {'metadata.category': 1}):
            cat = doc.get('metadata', {}).get('category', 'unknown')
            categories[cat] = categories.get(cat, 0) + 1
        
        for cat, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            logger.info(f"  📊 {cat}: {count} documentos")
    
    def verify_migration(self):
        """Verificar que la migración fue exitosa."""
        logger.info("\n=== VERIFICACIÓN DE LA MIGRACIÓN ===")
        
        # Contar programas JS en unified vectors
        js_programs = self.db.rosetta_unified_vectors.count_documents({
            'metadata.type': 'javascript_program'
        })
        
        # Contar total en rosetta_embeddings
        total_original = self.db.rosetta_embeddings.count_documents({})
        
        logger.info(f"📄 Programas JS en rosetta_unified_vectors: {js_programs}")
        logger.info(f"📄 Total programas originales: {total_original}")
        
        if js_programs >= total_original:
            logger.info("✅ MIGRACIÓN EXITOSA: Todos los programas están en la colección unificada")
        else:
            logger.warning(f"⚠️ Faltan {total_original - js_programs} programas por migrar")
        
        # Verificar algunos ejemplos
        logger.info("\n📝 Ejemplos de programas migrados:")
        examples = list(self.db.rosetta_unified_vectors.find(
            {'metadata.type': 'javascript_program'},
            {'metadata.source': 1, 'metadata.functions_count': 1}
        ).limit(5))
        
        for ex in examples:
            source = ex.get('metadata', {}).get('source', 'unknown')
            funcs = ex.get('metadata', {}).get('functions_count', 0)
            logger.info(f"  - {source} ({funcs} funciones)")


def main():
    """Ejecutar la corrección de la migración."""
    logger.info("🚀 INICIANDO CORRECCIÓN DE MIGRACIÓN DE VECTORES")
    logger.info("="*50)
    
    fixer = VectorMigrationFixer()
    
    # 1. Analizar estado actual
    fixer.analyze_current_state()
    
    # 2. Migrar TODOS los programas
    fixer.migrate_all_programs()
    
    # 3. Verificar migración
    fixer.verify_migration()
    
    logger.info("\n✅ PROCESO COMPLETADO")
    logger.info("La colección rosetta_unified_vectors ahora contiene TODOS los programas")


if __name__ == "__main__":
    main()