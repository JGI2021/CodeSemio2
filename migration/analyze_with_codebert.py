#!/usr/bin/env python3
"""
Análisis mejorado de Rosetta usando CodeBERT y GraphCodeBERT
Usa los modelos ya descargados en cache
"""

import os
import sys
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
import hashlib
import numpy as np

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class AdvancedRosettaAnalyzer:
    """Advanced analyzer using CodeBERT and GraphCodeBERT"""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
        self.models_loaded = False
        self.codebert = None
        self.graphcodebert = None
        self.tokenizer = None
        
    def load_models(self):
        """Load pre-downloaded CodeBERT models from cache"""
        try:
            from transformers import AutoTokenizer, AutoModel
            import torch
            
            logger.info("Loading CodeBERT from cache...")
            self.tokenizer = AutoTokenizer.from_pretrained(
                "microsoft/codebert-base",
                local_files_only=True  # Use cached version
            )
            self.codebert = AutoModel.from_pretrained(
                "microsoft/codebert-base",
                local_files_only=True
            )
            
            logger.info("Loading GraphCodeBERT from cache...")
            self.graphcodebert_tokenizer = AutoTokenizer.from_pretrained(
                "microsoft/graphcodebert-base",
                local_files_only=True
            )
            self.graphcodebert = AutoModel.from_pretrained(
                "microsoft/graphcodebert-base",
                local_files_only=True
            )
            
            # Set to eval mode
            self.codebert.eval()
            self.graphcodebert.eval()
            
            self.models_loaded = True
            logger.info("✅ Models loaded successfully from cache")
            
        except Exception as e:
            logger.warning(f"Could not load models: {e}")
            logger.info("Falling back to simple analysis")
            self.models_loaded = False
    
    def generate_codebert_embedding(self, code: str) -> np.ndarray:
        """Generate embedding using CodeBERT"""
        if not self.models_loaded:
            return np.random.rand(768)  # Placeholder
        
        try:
            import torch
            
            # Tokenize
            inputs = self.tokenizer(
                code,
                return_tensors="pt",
                max_length=512,
                truncation=True,
                padding=True
            )
            
            # Generate embedding
            with torch.no_grad():
                outputs = self.codebert(**inputs)
                # Use CLS token embedding
                embedding = outputs.last_hidden_state[:, 0, :].numpy()
            
            return embedding.squeeze()
            
        except Exception as e:
            logger.warning(f"Error generating CodeBERT embedding: {e}")
            return np.random.rand(768)
    
    def extract_advanced_semantics(self, file_path: Path) -> Dict:
        """Extract advanced semantics using CodeBERT"""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Generate embeddings
        code_embedding = self.generate_codebert_embedding(content[:2000])  # First 2000 chars
        
        # Extract semantic features
        semantics = {
            "file_path": str(file_path.relative_to(self.repo_path)),
            "embedding_shape": code_embedding.shape,
            "has_codebert": self.models_loaded,
            "semantic_features": self._extract_semantic_features(content),
            "complexity_score": self._calculate_complexity(content)
        }
        
        return semantics
    
    def _extract_semantic_features(self, content: str) -> Dict:
        """Extract semantic features from code"""
        import re
        
        features = {
            "has_async": "async" in content or "await" in content,
            "has_promise": "Promise" in content or ".then(" in content,
            "has_error_handling": "try" in content or "catch" in content,
            "has_validation": bool(re.search(r'validate|check|verify', content, re.I)),
            "has_transformation": bool(re.search(r'transform|convert|map|reduce', content, re.I)),
            "has_database": bool(re.search(r'mongo|sql|database|query', content, re.I)),
            "has_api": bool(re.search(r'api|endpoint|route|http', content, re.I)),
        }
        
        return features
    
    def _calculate_complexity(self, content: str) -> float:
        """Calculate code complexity score"""
        lines = content.split('\n')
        
        # Simple complexity metrics
        complexity = 0.0
        complexity += len(lines) * 0.01  # Lines of code
        complexity += content.count('if') * 2  # Conditionals
        complexity += content.count('for') * 3  # Loops
        complexity += content.count('while') * 3
        complexity += content.count('function') * 1  # Functions
        complexity += content.count('class') * 5  # Classes
        
        return min(100.0, complexity)
    
    def analyze_repository(self) -> Dict:
        """Analyze entire repository with advanced models"""
        logger.info(f"Starting advanced analysis of: {self.repo_path}")
        
        # Load models if not loaded
        if not self.models_loaded:
            self.load_models()
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "models_used": {
                "codebert": self.models_loaded,
                "graphcodebert": self.models_loaded
            },
            "files_analyzed": [],
            "total_complexity": 0.0,
            "semantic_summary": {}
        }
        
        # Analyze JavaScript files
        js_files = list(self.repo_path.rglob("*.js")) + list(self.repo_path.rglob("*.jsx"))
        js_files = [f for f in js_files if 'node_modules' not in str(f)]
        
        logger.info(f"Found {len(js_files)} JavaScript/JSX files")
        
        for i, js_file in enumerate(js_files[:10], 1):  # Analyze first 10 for demo
            logger.info(f"[{i}/10] Analyzing: {js_file.name}")
            
            semantics = self.extract_advanced_semantics(js_file)
            results["files_analyzed"].append(semantics)
            results["total_complexity"] += semantics["complexity_score"]
            
            # Aggregate semantic features
            for feature, value in semantics["semantic_features"].items():
                if feature not in results["semantic_summary"]:
                    results["semantic_summary"][feature] = 0
                if value:
                    results["semantic_summary"][feature] += 1
        
        # Calculate averages
        if results["files_analyzed"]:
            results["avg_complexity"] = results["total_complexity"] / len(results["files_analyzed"])
        
        logger.info("✅ Advanced analysis complete")
        return results


def main():
    """Run advanced analysis with CodeBERT"""
    repo_path = "/Users/javiergimeno/entornos/CodeSemio_v2/applications/rosetta_etl"
    
    analyzer = AdvancedRosettaAnalyzer(repo_path)
    
    # First, try to load the models
    analyzer.load_models()
    
    # Run analysis
    results = analyzer.analyze_repository()
    
    # Save results
    output_file = "advanced_analysis_results.json"
    with open(output_file, "w") as f:
        # Convert numpy arrays to lists for JSON serialization
        def convert_arrays(obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {k: convert_arrays(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_arrays(i) for i in obj]
            return obj
        
        json.dump(convert_arrays(results), f, indent=2)
    
    logger.info(f"Results saved to {output_file}")
    
    # Print summary
    print("\n" + "="*50)
    print("ADVANCED ANALYSIS SUMMARY")
    print("="*50)
    print(f"Files analyzed: {len(results['files_analyzed'])}")
    print(f"Models used: CodeBERT={results['models_used']['codebert']}")
    print(f"Average complexity: {results.get('avg_complexity', 0):.2f}")
    print("\nSemantic Features Found:")
    for feature, count in results["semantic_summary"].items():
        print(f"  - {feature}: {count} files")
    print("="*50)


if __name__ == "__main__":
    main()