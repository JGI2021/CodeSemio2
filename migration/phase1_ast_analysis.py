#!/usr/bin/env python3
"""
FASE 1: Análisis AST Completo con Tree-sitter
Según docs/rag-system/procesoCodeSemio.md
"""

import os
import sys
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import hashlib
from pymongo import MongoClient

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ASTAnalyzer:
    """
    Fase 1: Análisis AST completo con Tree-sitter
    Extrae la estructura sintáctica completa del código
    """
    
    def __init__(self, repo_path: str, db_name: str = "semantic_analysis_v2"):
        self.repo_path = Path(repo_path)
        self.db_name = db_name
        self.analysis_id = f"ast_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # MongoDB connection
        self.client = MongoClient('mongodb://localhost:27017/')
        self.db = self.client[db_name]
        
        # Initialize Tree-sitter
        self.parser = None
        self.language = None
        self._setup_tree_sitter()
        
    def _setup_tree_sitter(self):
        """Setup Tree-sitter for JavaScript/JSX parsing"""
        try:
            import tree_sitter
            import tree_sitter_javascript
            
            # Create parser
            self.parser = tree_sitter.Parser()
            
            # Load JavaScript language
            JS_LANGUAGE = tree_sitter.Language(tree_sitter_javascript.language(), "javascript")
            self.parser.set_language(JS_LANGUAGE)
            self.language = JS_LANGUAGE
            
            logger.info("✅ Tree-sitter initialized for JavaScript")
            
        except ImportError as e:
            logger.error(f"❌ Tree-sitter not properly installed: {e}")
            logger.info("Run: pip install tree-sitter tree-sitter-javascript")
            sys.exit(1)
    
    def parse_file(self, file_path: Path) -> Dict:
        """
        Parse a single file and extract complete AST
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse with tree-sitter
        tree = self.parser.parse(bytes(content, 'utf-8'))
        
        # Extract comprehensive AST information
        ast_data = {
            "file_path": str(file_path.relative_to(self.repo_path)),
            "file_hash": hashlib.md5(content.encode()).hexdigest(),
            "file_size": len(content),
            "lines_of_code": content.count('\n') + 1,
            "parse_tree": {
                "root_type": tree.root_node.type,
                "has_error": tree.root_node.has_error,
                "node_count": self._count_nodes(tree.root_node)
            },
            "imports": self._extract_imports(tree),
            "exports": self._extract_exports(tree),
            "functions": self._extract_functions(tree, content),
            "classes": self._extract_classes(tree, content),
            "variables": self._extract_variables(tree, content),
            "control_flow": self._extract_control_flow(tree),
            "dependencies": self._extract_dependencies(tree, content),
            "comments": self._extract_comments(content),
            "complexity_metrics": self._calculate_complexity(tree)
        }
        
        return ast_data
    
    def _count_nodes(self, node) -> int:
        """Count total nodes in AST"""
        count = 1
        for child in node.children:
            count += self._count_nodes(child)
        return count
    
    def _extract_imports(self, tree) -> List[Dict]:
        """Extract all import statements"""
        imports = []
        
        # Query for import declarations
        query = self.language.query("""
            (import_statement) @import
        """)
        
        captures = query.captures(tree.root_node)
        
        for node, _ in captures:
            import_text = node.text.decode('utf-8')
            
            # Parse import details
            source = None
            specifiers = []
            
            for child in node.children:
                if child.type == 'string':
                    source = child.text.decode('utf-8').strip('"\'')
                elif child.type == 'import_specifier':
                    specifiers.append(child.text.decode('utf-8'))
            
            imports.append({
                "statement": import_text,
                "source": source,
                "specifiers": specifiers,
                "line": node.start_point[0] + 1
            })
        
        return imports
    
    def _extract_exports(self, tree) -> List[Dict]:
        """Extract all export statements"""
        exports = []
        
        query = self.language.query("""
            (export_statement) @export
        """)
        
        captures = query.captures(tree.root_node)
        
        for node, _ in captures:
            export_text = node.text.decode('utf-8')
            
            export_type = "default" if "default" in export_text else "named"
            
            exports.append({
                "statement": export_text[:100],  # First 100 chars
                "type": export_type,
                "line": node.start_point[0] + 1
            })
        
        return exports
    
    def _extract_functions(self, tree, content: str) -> List[Dict]:
        """Extract all function declarations and expressions"""
        functions = []
        
        # Query for different function types
        query = self.language.query("""
            [
                (function_declaration
                    name: (identifier) @func_name)
                (variable_declarator
                    name: (identifier) @func_name
                    value: (arrow_function))
                (variable_declarator
                    name: (identifier) @func_name
                    value: (function))
                (method_definition
                    name: (property_identifier) @func_name)
            ]
        """)
        
        captures = query.captures(tree.root_node)
        
        for node, tag in captures:
            if tag == "func_name":
                func_name = node.text.decode('utf-8')
                
                # Find the function node (parent)
                func_node = node.parent
                while func_node and func_node.type not in ['function_declaration', 'variable_declarator', 'method_definition']:
                    func_node = func_node.parent
                
                if func_node:
                    # Extract parameters
                    params = []
                    for child in func_node.children:
                        if child.type == 'formal_parameters':
                            params = [p.text.decode('utf-8') for p in child.children if p.type == 'identifier']
                    
                    # Calculate function metrics
                    start_line = func_node.start_point[0] + 1
                    end_line = func_node.end_point[0] + 1
                    
                    functions.append({
                        "name": func_name,
                        "type": func_node.type,
                        "parameters": params,
                        "start_line": start_line,
                        "end_line": end_line,
                        "lines": end_line - start_line + 1,
                        "is_async": 'async' in func_node.text.decode('utf-8')[:50],
                        "is_generator": '*' in func_node.text.decode('utf-8')[:50]
                    })
        
        return functions
    
    def _extract_classes(self, tree, content: str) -> List[Dict]:
        """Extract all class declarations"""
        classes = []
        
        query = self.language.query("""
            (class_declaration
                name: (identifier) @class_name) @class
        """)
        
        captures = query.captures(tree.root_node)
        
        class_nodes = {}
        for node, tag in captures:
            if tag == "class":
                class_nodes[id(node)] = {"node": node, "methods": [], "properties": []}
            elif tag == "class_name":
                parent_id = id(node.parent)
                if parent_id in class_nodes:
                    class_nodes[parent_id]["name"] = node.text.decode('utf-8')
        
        for class_info in class_nodes.values():
            if "name" in class_info:
                class_node = class_info["node"]
                
                # Extract methods and properties
                for child in class_node.children:
                    if child.type == 'class_body':
                        for member in child.children:
                            if member.type == 'method_definition':
                                method_name = None
                                for m_child in member.children:
                                    if m_child.type == 'property_identifier':
                                        method_name = m_child.text.decode('utf-8')
                                if method_name:
                                    class_info["methods"].append(method_name)
                
                classes.append({
                    "name": class_info["name"],
                    "methods": class_info["methods"],
                    "start_line": class_node.start_point[0] + 1,
                    "end_line": class_node.end_point[0] + 1
                })
        
        return classes
    
    def _extract_variables(self, tree, content: str) -> Dict:
        """Extract variable declarations and their types"""
        variables = {
            "const": [],
            "let": [],
            "var": []
        }
        
        query = self.language.query("""
            (variable_declaration
                (variable_declarator
                    name: (identifier) @var_name)) @var_decl
        """)
        
        captures = query.captures(tree.root_node)
        
        for node, tag in captures:
            if tag == "var_decl":
                # Determine variable type (const, let, var)
                var_type = "var"
                if node.text.decode('utf-8').startswith('const'):
                    var_type = "const"
                elif node.text.decode('utf-8').startswith('let'):
                    var_type = "let"
            elif tag == "var_name":
                variables[var_type].append(node.text.decode('utf-8'))
        
        return variables
    
    def _extract_control_flow(self, tree) -> Dict:
        """Extract control flow structures"""
        control_flow = {
            "if_statements": 0,
            "for_loops": 0,
            "while_loops": 0,
            "switch_statements": 0,
            "try_catch": 0,
            "ternary_operators": 0
        }
        
        queries = {
            "if_statements": "(if_statement) @item",
            "for_loops": "(for_statement) @item",
            "while_loops": "(while_statement) @item", 
            "switch_statements": "(switch_statement) @item",
            "try_catch": "(try_statement) @item",
            "ternary_operators": "(ternary_expression) @item"
        }
        
        for key, query_str in queries.items():
            query = self.language.query(query_str)
            captures = query.captures(tree.root_node)
            control_flow[key] = len(captures)
        
        return control_flow
    
    def _extract_dependencies(self, tree, content: str) -> List[str]:
        """Extract external dependencies from imports"""
        deps = set()
        
        for imp in self._extract_imports(tree):
            source = imp.get('source', '')
            if source and not source.startswith('.'):
                # External dependency
                deps.add(source.split('/')[0])
        
        return list(deps)
    
    def _extract_comments(self, content: str) -> Dict:
        """Extract comments and documentation"""
        import re
        
        single_line = re.findall(r'//.*$', content, re.MULTILINE)
        multi_line = re.findall(r'/\*[\s\S]*?\*/', content)
        jsdoc = re.findall(r'/\*\*[\s\S]*?\*/', content)
        
        return {
            "single_line_count": len(single_line),
            "multi_line_count": len(multi_line),
            "jsdoc_count": len(jsdoc),
            "has_documentation": len(jsdoc) > 0
        }
    
    def _calculate_complexity(self, tree) -> Dict:
        """Calculate cyclomatic complexity and other metrics"""
        complexity = {
            "cyclomatic": 1,  # Base complexity
            "cognitive": 0,
            "nesting_depth": 0
        }
        
        # Count decision points for cyclomatic complexity
        decision_points = [
            "(if_statement)",
            "(for_statement)",
            "(while_statement)",
            "(do_statement)",
            "(switch_case)",
            "(ternary_expression)",
            "(catch_clause)",
            "(logical_expression)"
        ]
        
        for pattern in decision_points:
            query = self.language.query(f"{pattern} @item")
            captures = query.captures(tree.root_node)
            complexity["cyclomatic"] += len(captures)
        
        # Calculate nesting depth
        complexity["nesting_depth"] = self._calculate_max_depth(tree.root_node)
        
        # Cognitive complexity (simplified)
        complexity["cognitive"] = complexity["cyclomatic"] + complexity["nesting_depth"]
        
        return complexity
    
    def _calculate_max_depth(self, node, current_depth=0) -> int:
        """Calculate maximum nesting depth"""
        if not node.children:
            return current_depth
        
        max_depth = current_depth
        for child in node.children:
            if child.type in ['if_statement', 'for_statement', 'while_statement', 'function_declaration', 'arrow_function']:
                child_depth = self._calculate_max_depth(child, current_depth + 1)
                max_depth = max(max_depth, child_depth)
            else:
                child_depth = self._calculate_max_depth(child, current_depth)
                max_depth = max(max_depth, child_depth)
        
        return max_depth
    
    def analyze_repository(self) -> Dict:
        """
        Run complete AST analysis on repository
        Following Phase 1 of procesoCodeSemio.md
        """
        logger.info("="*50)
        logger.info("FASE 1: ANÁLISIS AST COMPLETO")
        logger.info("="*50)
        
        # Initialize analysis record
        self.db.analysis_runs.insert_one({
            "analysis_id": self.analysis_id,
            "phase": "PHASE_1_AST",
            "timestamp": datetime.now(),
            "status": "in_progress"
        })
        
        results = {
            "analysis_id": self.analysis_id,
            "repository": str(self.repo_path),
            "timestamp": datetime.now().isoformat(),
            "total_files": 0,
            "total_functions": 0,
            "total_classes": 0,
            "total_lines": 0,
            "files": [],
            "aggregate_metrics": {
                "imports": {},
                "dependencies": set(),
                "complexity": {
                    "total_cyclomatic": 0,
                    "max_cyclomatic": 0,
                    "avg_cyclomatic": 0
                }
            }
        }
        
        # Find all JavaScript files
        js_files = list(self.repo_path.rglob("*.js"))
        jsx_files = list(self.repo_path.rglob("*.jsx"))
        all_files = js_files + jsx_files
        
        # Filter out node_modules
        all_files = [f for f in all_files if 'node_modules' not in str(f)]
        
        logger.info(f"Found {len(all_files)} JavaScript files ({len(js_files)} .js, {len(jsx_files)} .jsx)")
        
        for i, file_path in enumerate(all_files, 1):
            logger.info(f"[{i}/{len(all_files)}] Analyzing: {file_path.name}")
            
            try:
                # Parse file
                ast_data = self.parse_file(file_path)
                
                # Store in MongoDB
                ast_data["analysis_id"] = self.analysis_id
                ast_data["timestamp"] = datetime.now()
                
                self.db.syntactic_analysis.insert_one(ast_data)
                
                # Update aggregate metrics
                results["total_files"] += 1
                results["total_functions"] += len(ast_data["functions"])
                results["total_classes"] += len(ast_data["classes"])
                results["total_lines"] += ast_data["lines_of_code"]
                
                # Track dependencies
                for dep in ast_data["dependencies"]:
                    results["aggregate_metrics"]["dependencies"].add(dep)
                
                # Track complexity
                cyclo = ast_data["complexity_metrics"]["cyclomatic"]
                results["aggregate_metrics"]["complexity"]["total_cyclomatic"] += cyclo
                results["aggregate_metrics"]["complexity"]["max_cyclomatic"] = max(
                    results["aggregate_metrics"]["complexity"]["max_cyclomatic"],
                    cyclo
                )
                
                # Add to results
                results["files"].append({
                    "path": ast_data["file_path"],
                    "functions": len(ast_data["functions"]),
                    "classes": len(ast_data["classes"]),
                    "complexity": cyclo
                })
                
            except Exception as e:
                logger.error(f"Error analyzing {file_path}: {e}")
        
        # Calculate averages
        if results["total_files"] > 0:
            results["aggregate_metrics"]["complexity"]["avg_cyclomatic"] = (
                results["aggregate_metrics"]["complexity"]["total_cyclomatic"] / results["total_files"]
            )
        
        # Convert set to list for JSON
        results["aggregate_metrics"]["dependencies"] = list(results["aggregate_metrics"]["dependencies"])
        
        # Update analysis status
        self.db.analysis_runs.update_one(
            {"analysis_id": self.analysis_id},
            {"$set": {
                "status": "completed",
                "phase": "PHASE_1_COMPLETE",
                "results_summary": {
                    "total_files": results["total_files"],
                    "total_functions": results["total_functions"],
                    "total_classes": results["total_classes"]
                }
            }}
        )
        
        # Save results to file
        with open("phase1_ast_results.json", "w") as f:
            json.dump(results, f, indent=2)
        
        logger.info("="*50)
        logger.info("FASE 1 COMPLETADA")
        logger.info(f"Archivos analizados: {results['total_files']}")
        logger.info(f"Funciones detectadas: {results['total_functions']}")
        logger.info(f"Clases detectadas: {results['total_classes']}")
        logger.info(f"Líneas de código: {results['total_lines']}")
        logger.info(f"Dependencias externas: {len(results['aggregate_metrics']['dependencies'])}")
        logger.info("="*50)
        
        return results


def main():
    """Execute Phase 1: AST Analysis"""
    repo_path = "/Users/javiergimeno/entornos/CodeSemio_v2/applications/rosetta_etl"
    
    if not Path(repo_path).exists():
        logger.error(f"Repository not found: {repo_path}")
        return
    
    analyzer = ASTAnalyzer(repo_path)
    results = analyzer.analyze_repository()
    
    print("\n📊 RESUMEN DE ANÁLISIS AST")
    print(f"Total archivos: {results['total_files']}")
    print(f"Total funciones: {results['total_functions']}")
    print(f"Total clases: {results['total_classes']}")
    print(f"Complejidad ciclomática promedio: {results['aggregate_metrics']['complexity']['avg_cyclomatic']:.2f}")
    print(f"Dependencias externas: {', '.join(results['aggregate_metrics']['dependencies'][:10])}")


if __name__ == "__main__":
    main()