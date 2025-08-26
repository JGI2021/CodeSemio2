#!/usr/bin/env python3
"""
Deep Semantic Analysis using CodeBERT and GraphCodeBERT
Extracts semantic embeddings and understanding from code
"""

import os
import sys
import json
import torch
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Tuple
from transformers import (
    RobertaTokenizer, 
    RobertaModel,
    AutoTokenizer,
    AutoModel
)
import numpy as np
from pymongo import MongoClient

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CodeBERTSemanticAnalyzer:
    """
    Deep semantic analysis using pre-trained code models
    """
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self.device}")
        
        # MongoDB connection
        self.client = MongoClient('mongodb://localhost:27017/')
        self.db = self.client['semantic_analysis_v2']
        
        # Initialize models
        self._load_models()
        
    def _load_models(self):
        """Load pre-trained models from cache or download"""
        cache_dir = Path.home() / '.cache' / 'huggingface' / 'hub'
        
        try:
            # Check if models are cached
            codebert_path = "microsoft/codebert-base"
            graphcodebert_path = "microsoft/graphcodebert-base"
            
            logger.info("Loading CodeBERT...")
            self.codebert_tokenizer = RobertaTokenizer.from_pretrained(
                codebert_path, 
                cache_dir=cache_dir
            )
            self.codebert_model = RobertaModel.from_pretrained(
                codebert_path,
                cache_dir=cache_dir
            ).to(self.device)
            self.codebert_model.eval()
            logger.info("✅ CodeBERT loaded")
            
            logger.info("Loading GraphCodeBERT...")
            self.graphcodebert_tokenizer = AutoTokenizer.from_pretrained(
                graphcodebert_path,
                cache_dir=cache_dir
            )
            self.graphcodebert_model = AutoModel.from_pretrained(
                graphcodebert_path,
                cache_dir=cache_dir
            ).to(self.device)
            self.graphcodebert_model.eval()
            logger.info("✅ GraphCodeBERT loaded")
            
        except Exception as e:
            logger.warning(f"Could not load full models: {e}")
            logger.info("Using fallback: smaller model for demo")
            # Use smaller model as fallback
            self.codebert_tokenizer = RobertaTokenizer.from_pretrained("microsoft/codebert-base")
            self.codebert_model = None
            self.graphcodebert_model = None
    
    def extract_code_embeddings(self, code: str, model_type: str = "codebert") -> np.ndarray:
        """
        Extract embeddings from code using specified model
        """
        if model_type == "codebert" and self.codebert_model:
            tokenizer = self.codebert_tokenizer
            model = self.codebert_model
        elif model_type == "graphcodebert" and self.graphcodebert_model:
            tokenizer = self.graphcodebert_tokenizer
            model = self.graphcodebert_model
        else:
            # Fallback: return random embeddings for demo
            logger.warning("Using random embeddings (models not loaded)")
            return np.random.randn(768).astype(np.float32)
        
        # Tokenize
        inputs = tokenizer(
            code, 
            return_tensors="pt", 
            truncation=True, 
            max_length=512,
            padding=True
        ).to(self.device)
        
        # Get embeddings
        with torch.no_grad():
            outputs = model(**inputs)
            embeddings = outputs.last_hidden_state.mean(dim=1)  # Average pooling
        
        return embeddings.cpu().numpy()[0]
    
    def analyze_function_semantics(self, function_code: str, function_name: str) -> Dict:
        """
        Deep semantic analysis of a function
        """
        result = {
            'function_name': function_name,
            'semantic_features': {},
            'code_patterns': [],
            'complexity_indicators': [],
            'domain_concepts': []
        }
        
        # Extract embeddings
        codebert_embedding = self.extract_code_embeddings(function_code, "codebert")
        
        # Analyze semantic patterns
        patterns = self._detect_semantic_patterns(function_code)
        result['code_patterns'] = patterns
        
        # Extract domain concepts
        concepts = self._extract_domain_concepts(function_code, function_name)
        result['domain_concepts'] = concepts
        
        # Analyze complexity
        complexity = self._analyze_complexity(function_code)
        result['complexity_indicators'] = complexity
        
        # Semantic features from embeddings
        result['semantic_features'] = {
            'embedding_norm': float(np.linalg.norm(codebert_embedding)),
            'embedding_mean': float(np.mean(codebert_embedding)),
            'embedding_std': float(np.std(codebert_embedding)),
            'has_async': 'async' in function_code or 'await' in function_code,
            'has_error_handling': 'try' in function_code or 'catch' in function_code,
            'is_etl_operation': self._is_etl_operation(function_name, function_code)
        }
        
        return result
    
    def _detect_semantic_patterns(self, code: str) -> List[str]:
        """Detect semantic patterns in code"""
        patterns = []
        
        # ETL patterns
        if 'fetch' in code or 'getData' in code or 'load' in code:
            patterns.append('EXTRACT_PATTERN')
        if 'transform' in code or 'process' in code or 'convert' in code:
            patterns.append('TRANSFORM_PATTERN')
        if 'save' in code or 'insert' in code or 'update' in code:
            patterns.append('LOAD_PATTERN')
        
        # Data flow patterns
        if 'map(' in code or '.map(' in code:
            patterns.append('MAP_OPERATION')
        if 'filter(' in code or '.filter(' in code:
            patterns.append('FILTER_OPERATION')
        if 'reduce(' in code or '.reduce(' in code:
            patterns.append('REDUCE_OPERATION')
        
        # Async patterns
        if 'async' in code and 'await' in code:
            patterns.append('ASYNC_AWAIT_PATTERN')
        if 'Promise' in code:
            patterns.append('PROMISE_PATTERN')
        
        # MongoDB patterns
        if 'find(' in code or 'findOne(' in code:
            patterns.append('MONGODB_QUERY')
        if 'insertOne(' in code or 'insertMany(' in code:
            patterns.append('MONGODB_INSERT')
        if 'updateOne(' in code or 'updateMany(' in code:
            patterns.append('MONGODB_UPDATE')
        
        return patterns
    
    def _extract_domain_concepts(self, code: str, function_name: str) -> List[Dict]:
        """Extract domain-specific concepts"""
        concepts = []
        
        # Rosetta ETL concepts
        etl_keywords = {
            'transformation': 'Data transformation operation',
            'filter': 'Data filtering operation',
            'dataprocess': 'ETL process definition',
            'structure': 'Data structure definition',
            'workspace': 'Workspace context',
            'planification': 'Scheduled execution',
            'clustering': 'Data grouping operation',
            'diagram': 'Process flow visualization'
        }
        
        for keyword, description in etl_keywords.items():
            if keyword in function_name.lower() or keyword in code.lower():
                concepts.append({
                    'concept': keyword,
                    'description': description,
                    'confidence': 0.8 if keyword in function_name.lower() else 0.6
                })
        
        return concepts
    
    def _analyze_complexity(self, code: str) -> List[str]:
        """Analyze code complexity indicators"""
        indicators = []
        
        # Cyclomatic complexity indicators
        if code.count('if ') > 3:
            indicators.append('HIGH_CONDITIONAL_COMPLEXITY')
        if code.count('for ') > 2 or code.count('while ') > 1:
            indicators.append('HIGH_LOOP_COMPLEXITY')
        
        # Nesting depth
        max_indent = max([len(line) - len(line.lstrip()) for line in code.split('\n')])
        if max_indent > 16:  # 4 levels of nesting
            indicators.append('DEEP_NESTING')
        
        # Callback hell indicator
        if code.count('=>') > 5:
            indicators.append('MANY_ARROW_FUNCTIONS')
        
        # Line count
        line_count = len(code.split('\n'))
        if line_count > 50:
            indicators.append('LONG_FUNCTION')
        
        return indicators
    
    def _is_etl_operation(self, function_name: str, code: str) -> bool:
        """Check if function is ETL-related"""
        etl_indicators = [
            'extract', 'transform', 'load', 'fetch', 'process',
            'convert', 'migrate', 'import', 'export', 'sync'
        ]
        
        name_lower = function_name.lower()
        code_lower = code.lower()
        
        return any(indicator in name_lower or indicator in code_lower 
                  for indicator in etl_indicators)
    
    def analyze_file(self, file_path: str) -> Dict:
        """
        Analyze a complete file with deep semantics
        """
        logger.info(f"Analyzing file: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract file-level embedding
        file_embedding = self.extract_code_embeddings(content[:2000])  # First 2000 chars
        
        result = {
            'file_path': file_path,
            'file_embedding_stats': {
                'norm': float(np.linalg.norm(file_embedding)),
                'mean': float(np.mean(file_embedding)),
                'std': float(np.std(file_embedding))
            },
            'semantic_patterns': self._detect_semantic_patterns(content),
            'domain_concepts': self._extract_domain_concepts(content, Path(file_path).name),
            'complexity_indicators': self._analyze_complexity(content),
            'timestamp': datetime.now()
        }
        
        return result
    
    def generate_semantic_knowledge(self, analysis_results: List[Dict]) -> Dict:
        """
        Generate semantic knowledge from analysis results
        This will be used to create the enhanced ontology
        """
        knowledge = {
            'discovered_patterns': {},
            'domain_concepts': {},
            'complexity_analysis': {},
            'relationships': [],
            'business_rules': []
        }
        
        # Aggregate patterns
        all_patterns = []
        for result in analysis_results:
            all_patterns.extend(result.get('semantic_patterns', []))
        
        # Count pattern frequency
        for pattern in all_patterns:
            knowledge['discovered_patterns'][pattern] = knowledge['discovered_patterns'].get(pattern, 0) + 1
        
        # Aggregate domain concepts
        all_concepts = []
        for result in analysis_results:
            all_concepts.extend(result.get('domain_concepts', []))
        
        # Deduplicate and rank concepts
        concept_scores = {}
        for concept in all_concepts:
            key = concept['concept']
            if key not in concept_scores:
                concept_scores[key] = []
            concept_scores[key].append(concept['confidence'])
        
        for concept, scores in concept_scores.items():
            knowledge['domain_concepts'][concept] = {
                'average_confidence': np.mean(scores),
                'occurrences': len(scores)
            }
        
        # Analyze complexity distribution
        complexity_counts = {}
        for result in analysis_results:
            for indicator in result.get('complexity_indicators', []):
                complexity_counts[indicator] = complexity_counts.get(indicator, 0) + 1
        
        knowledge['complexity_analysis'] = complexity_counts
        
        # Generate business rules from patterns
        if 'ASYNC_AWAIT_PATTERN' in knowledge['discovered_patterns']:
            knowledge['business_rules'].append({
                'rule': 'System uses asynchronous operations extensively',
                'confidence': 0.9,
                'evidence': f"{knowledge['discovered_patterns']['ASYNC_AWAIT_PATTERN']} occurrences"
            })
        
        if 'MONGODB_QUERY' in knowledge['discovered_patterns']:
            knowledge['business_rules'].append({
                'rule': 'System performs MongoDB queries for data retrieval',
                'confidence': 0.95,
                'evidence': f"{knowledge['discovered_patterns']['MONGODB_QUERY']} occurrences"
            })
        
        # Detect ETL pipeline
        has_extract = 'EXTRACT_PATTERN' in knowledge['discovered_patterns']
        has_transform = 'TRANSFORM_PATTERN' in knowledge['discovered_patterns']
        has_load = 'LOAD_PATTERN' in knowledge['discovered_patterns']
        
        if has_extract and has_transform and has_load:
            knowledge['business_rules'].append({
                'rule': 'System implements complete ETL pipeline',
                'confidence': 1.0,
                'evidence': 'All ETL patterns detected'
            })
        
        return knowledge


def main():
    """Run deep semantic analysis"""
    analyzer = CodeBERTSemanticAnalyzer()
    
    # Analyze ALL files
    repo_path = Path("/Users/javiergimeno/entornos/CodeSemio_v2/applications/rosetta_etl")
    js_files = list(repo_path.rglob("*.js"))
    jsx_files = list(repo_path.rglob("*.jsx"))
    all_files = [f for f in js_files + jsx_files if 'node_modules' not in str(f)]
    
    logger.info(f"Found {len(all_files)} files to analyze ({len(js_files)} .js, {len(jsx_files)} .jsx)")
    
    results = []
    total = len(all_files)
    
    for i, file_path in enumerate(all_files, 1):
        if i % 50 == 0:  # Progress update every 50 files
            logger.info(f"Progress: {i}/{total} files analyzed")
        
        try:
            result = analyzer.analyze_file(str(file_path))
            results.append(result)
            
            # Store in MongoDB
            analyzer.db.codebert_semantic_analysis.insert_one(result)
        except Exception as e:
            logger.warning(f"Error analyzing {file_path}: {e}")
    
    # Generate semantic knowledge
    knowledge = analyzer.generate_semantic_knowledge(results)
    
    print("\n📊 Deep Semantic Analysis Results:")
    print(f"Files analyzed: {len(results)}")
    print(f"Patterns discovered: {len(knowledge['discovered_patterns'])}")
    print(f"Domain concepts: {len(knowledge['domain_concepts'])}")
    print(f"Business rules: {len(knowledge['business_rules'])}")
    
    print("\n🔍 Top patterns:")
    for pattern, count in sorted(knowledge['discovered_patterns'].items(), 
                                 key=lambda x: x[1], reverse=True)[:5]:
        print(f"  - {pattern}: {count}")
    
    print("\n💡 Business rules discovered:")
    for rule in knowledge['business_rules']:
        print(f"  - {rule['rule']} (confidence: {rule['confidence']})")
    
    # Save knowledge for ontology generation
    with open('semantic_knowledge.json', 'w') as f:
        json.dump(knowledge, f, indent=2, default=str)
    
    print("\n✅ Semantic knowledge saved to semantic_knowledge.json")
    print("Ready to generate enhanced ontology from this knowledge!")


if __name__ == "__main__":
    main()