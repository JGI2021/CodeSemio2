#!/usr/bin/env python3
"""
Análisis Completo de Colecciones MongoDB y Origen de Datos
===========================================================
"""

from pymongo import MongoClient
from collections import defaultdict
import json

client = MongoClient('mongodb://localhost:27017/')
db = client['semantic_analysis_db']

print("=" * 80)
print("ANÁLISIS COMPLETO DE COLECCIONES Y ORIGEN DE DATOS")
print("=" * 80)

# 1. ANALIZAR TODAS LAS COLECCIONES
print("\n📚 1. TODAS LAS COLECCIONES EN LA BASE DE DATOS:")
print("-" * 50)

all_collections = db.list_collection_names()
for coll_name in sorted(all_collections):
    count = db[coll_name].count_documents({})
    sample = db[coll_name].find_one()
    
    print(f"\n📦 {coll_name}: {count} documentos")
    if sample and count > 0:
        fields = list(sample.keys())[:8]  # Primeros 8 campos
        print(f"   Campos: {fields}")
        
        # Verificar si tiene embeddings
        if 'embedding' in sample:
            emb_size = len(sample['embedding']) if isinstance(sample['embedding'], list) else 'N/A'
            print(f"   ✅ Tiene embeddings: {emb_size} dimensiones")

# 2. ANALIZAR COLECCIONES DE PROGRAMAS (ROSETTA)
print("\n" + "=" * 80)
print("📂 2. ANÁLISIS DETALLADO DE COLECCIONES CON PROGRAMAS JAVASCRIPT:")
print("-" * 50)

# rosetta_embeddings - Colección principal con los 304 programas
print("\n🔸 rosetta_embeddings (304 programas originales):")
print("   ORIGEN: Generada por analyze_rosetta_complete.py")
print("   CONTENIDO: Un documento por cada archivo JS en /applications/rosetta_etl/")
print("   PROCESO: CodeBERT/GraphCodeBERT → Embeddings 768 dims")

# Ver estructura de un documento
sample_emb = db.rosetta_embeddings.find_one()
if sample_emb:
    print("\n   Estructura del documento:")
    for key, value in sample_emb.items():
        if key == 'embedding':
            print(f"     - {key}: vector de {len(value)} dimensiones")
        elif key == '_id':
            continue
        elif isinstance(value, list):
            print(f"     - {key}: lista con {len(value)} elementos")
        elif isinstance(value, dict):
            print(f"     - {key}: diccionario con {len(value)} campos")
        else:
            print(f"     - {key}: {type(value).__name__}")

# rosetta_rag_final - Versión enriquecida
print("\n🔸 rosetta_rag_final (304 programas enriquecidos):")
print("   ORIGEN: Generada por generate_rosetta_rag_complete.py")
print("   CONTENIDO: Mismos 304 archivos pero con metadata adicional")
print("   ENRIQUECIMIENTO: Summaries, technical descriptions, semantic tags")

sample_rag = db.rosetta_rag_final.find_one()
if sample_rag:
    print("\n   Campos adicionales vs rosetta_embeddings:")
    rag_keys = set(sample_rag.keys())
    emb_keys = set(sample_emb.keys()) if sample_emb else set()
    additional = rag_keys - emb_keys
    for field in list(additional)[:10]:
        print(f"     + {field}")

# rosetta_rag_index - Subset procesado
print("\n🔸 rosetta_rag_index (254 documentos):")
print("   ORIGEN: Subset de rosetta_rag_final")
print("   CONTENIDO: Solo archivos .js (excluye .json, etc.)")

# 3. ENCONTRAR LOS PROGRAMAS FALTANTES
print("\n" + "=" * 80)
print("🔍 3. IDENTIFICACIÓN DE PROGRAMAS FALTANTES:")
print("-" * 50)

# Obtener todos los file_names de rosetta_embeddings
all_files_embeddings = set()
for doc in db.rosetta_embeddings.find({}, {'file_name': 1}):
    if 'file_name' in doc:
        all_files_embeddings.add(doc['file_name'])

print(f"\n📄 Total archivos en rosetta_embeddings: {len(all_files_embeddings)}")

# Obtener los que ya están en unified
migrated_files = set()
for doc in db.rosetta_unified_vectors.find({'metadata.type': 'javascript_program'}, {'metadata.source': 1}):
    source = doc.get('metadata', {}).get('source')
    if source:
        migrated_files.add(source)

print(f"✅ Archivos ya migrados a unified: {len(migrated_files)}")

# Encontrar los faltantes
missing_files = all_files_embeddings - migrated_files
print(f"❌ Archivos faltantes: {len(missing_files)}")

if missing_files:
    print("\nPrimeros 20 archivos faltantes:")
    for i, file_name in enumerate(sorted(missing_files)[:20], 1):
        # Verificar por qué no se migró
        doc = db.rosetta_embeddings.find_one({'file_name': file_name})
        if doc:
            has_emb = 'embedding' in doc and doc['embedding']
            print(f"   {i}. {file_name} - Embedding: {'Sí' if has_emb else 'No'}")

# 4. EXPLICACIÓN DE OTRAS COLECCIONES
print("\n" + "=" * 80)
print("📊 4. EXPLICACIÓN DE OTRAS COLECCIONES IMPORTANTES:")
print("-" * 50)

print("""
🔹 rosetta_complete_rag (44 docs):
   - ORIGEN: populate_rosetta_rag.py
   - CONTENIDO: Documentación manual y semántica adicional
   - NO son programas, son textos explicativos

🔹 error_handling_semantics (6 docs):
   - ORIGEN: add_error_handling_semantics.py  
   - CONTENIDO: Documentación del sistema de errores
   - Textos descriptivos sobre manejo de errores

🔹 code_embeddings_advanced (2662 docs):
   - ORIGEN: Análisis anterior con CodeT5
   - CONTENIDO: Fragmentos de código, no archivos completos
   - NO tiene embeddings (solo metadata)

🔹 semantic_graph_normalized:
   - ORIGEN: Grafo semántico RDF
   - CONTENIDO: Triples de ontología
   
🔹 rosetta_unified_vectors (283 docs actual):
   - ORIGEN: Unificación de todas las anteriores
   - OBJETIVO: Single source of truth
   - PROBLEMA: Faltan 71 programas JS
""")

# 5. ANÁLISIS DE COLISIONES DE IDs
print("\n" + "=" * 80)
print("🔑 5. ANÁLISIS DE COLISIONES DE IDs:")
print("-" * 50)

# Ver si hay IDs duplicados que causaron pérdida
id_analysis = defaultdict(list)
for doc in db.rosetta_embeddings.find({}, {'file_name': 1}):
    if 'file_name' in doc:
        # El ID se genera como: program_<filename_sin_puntos>
        generated_id = f"program_{doc['file_name'].replace('.', '_')}"
        id_analysis[generated_id].append(doc['file_name'])

# Encontrar colisiones
collisions = {k: v for k, v in id_analysis.items() if len(v) > 1}
if collisions:
    print("\n⚠️ IDs que colisionan:")
    for id_val, files in list(collisions.items())[:10]:
        print(f"   ID: {id_val}")
        for f in files:
            print(f"      - {f}")

# 6. RESUMEN Y RECOMENDACIONES
print("\n" + "=" * 80)
print("📋 6. RESUMEN Y SOLUCIÓN:")
print("-" * 50)

print(f"""
ESTADO ACTUAL:
- Tenemos 304 programas JS en rosetta_embeddings (fuente original)
- Solo {len(migrated_files)} están en rosetta_unified_vectors
- Faltan {len(missing_files)} programas

ORIGEN DE LOS DATOS:
1. rosetta_embeddings: Análisis CodeBERT de TODOS los .js files
2. rosetta_rag_final: Mismos archivos con metadata enriquecida
3. rosetta_complete_rag: Documentación adicional (no programas)
4. error_handling_semantics: Documentación de errores

SOLUCIÓN NECESARIA:
1. Usar IDs únicos para evitar colisiones
2. Migrar los {len(missing_files)} programas faltantes
3. Mantener separación entre programas y documentación
4. Total esperado: ~354 documentos (304 programas + 50 docs)
""")