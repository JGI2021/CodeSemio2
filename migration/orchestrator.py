#!/usr/bin/env python3
"""
Orquestador Maestro del Sistema MCP-RAG
Coordina la ejecución de las 4 fases según procesoCodeSemio.md
"""

import os
import sys
import json
import yaml
import logging
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
from pymongo import MongoClient
from dataclasses import dataclass

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('orchestrator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class PhaseConfig:
    """Configuration for each analysis phase"""
    name: str
    script: str
    input_collection: Optional[str]
    output_collection: str
    required: bool = True
    timeout: int = 300  # seconds


class MCP_RAG_Orchestrator:
    """
    Master orchestrator for the 4-phase MCP-RAG system
    Coordinates execution of separate analysis modules
    """
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self.analysis_id = f"orchestrated_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # MongoDB connection
        self.client = MongoClient(self.config.get('mongodb_uri', 'mongodb://localhost:27017/'))
        self.db = self.client[self.config.get('database', 'semantic_analysis_v2')]
        
        # Phase definitions
        self.phases = [
            PhaseConfig(
                name="PHASE_1_AST",
                script="phase1_ast/run_ast_analysis.py",
                input_collection=None,
                output_collection="syntactic_analysis"
            ),
            PhaseConfig(
                name="PHASE_2_SEMANTIC",
                script="phase2_semantic/run_semantic_extraction.py",
                input_collection="syntactic_analysis",
                output_collection="semantic_analysis"
            ),
            PhaseConfig(
                name="PHASE_3_RAG",
                script="phase3_rag/run_rag_construction.py",
                input_collection="semantic_analysis",
                output_collection="rag_chunks"
            ),
            PhaseConfig(
                name="PHASE_4_MCP",
                script="phase4_mcp/run_mcp_integration.py",
                input_collection="rag_chunks",
                output_collection="mcp_tools"
            )
        ]
        
        # Initialize orchestration record
        self._init_orchestration()
    
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from YAML or use defaults"""
        if Path(config_path).exists():
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        else:
            # Default configuration
            return {
                'mongodb_uri': 'mongodb://localhost:27017/',
                'database': 'semantic_analysis_v2',
                'repository_path': '/Users/javiergimeno/entornos/CodeSemio_v2/applications/rosetta_etl',
                'max_parallel_workers': 4,
                'enable_caching': True
            }
    
    def _init_orchestration(self):
        """Initialize orchestration tracking in database"""
        self.db.orchestration_runs.insert_one({
            'analysis_id': self.analysis_id,
            'started_at': datetime.now(),
            'status': 'initialized',
            'config': self.config,
            'phases': []
        })
        logger.info(f"Orchestration initialized: {self.analysis_id}")
    
    def execute_phase(self, phase: PhaseConfig) -> Dict:
        """
        Execute a single analysis phase as a separate process
        """
        logger.info(f"{'='*50}")
        logger.info(f"Executing {phase.name}")
        logger.info(f"{'='*50}")
        
        start_time = datetime.now()
        
        # Prepare environment variables
        env = os.environ.copy()
        env['ANALYSIS_ID'] = self.analysis_id
        env['MONGODB_URI'] = self.config['mongodb_uri']
        env['DATABASE_NAME'] = self.config['database']
        env['REPOSITORY_PATH'] = self.config['repository_path']
        
        if phase.input_collection:
            env['INPUT_COLLECTION'] = phase.input_collection
        env['OUTPUT_COLLECTION'] = phase.output_collection
        
        # Check if script exists
        script_path = Path(phase.script)
        if not script_path.exists():
            # Fallback to simple execution
            logger.warning(f"Script {phase.script} not found, using fallback")
            return self._fallback_execution(phase)
        
        try:
            # Execute phase script as subprocess
            result = subprocess.run(
                [sys.executable, phase.script],
                env=env,
                capture_output=True,
                text=True,
                timeout=phase.timeout
            )
            
            if result.returncode == 0:
                status = 'completed'
                logger.info(f"✅ {phase.name} completed successfully")
            else:
                status = 'failed'
                logger.error(f"❌ {phase.name} failed: {result.stderr}")
            
            # Record phase execution
            phase_result = {
                'phase': phase.name,
                'status': status,
                'start_time': start_time,
                'end_time': datetime.now(),
                'duration_seconds': (datetime.now() - start_time).total_seconds(),
                'stdout': result.stdout[-1000:] if result.stdout else None,  # Last 1000 chars
                'stderr': result.stderr[-1000:] if result.stderr else None
            }
            
        except subprocess.TimeoutExpired:
            status = 'timeout'
            logger.error(f"⏱️ {phase.name} timed out after {phase.timeout}s")
            phase_result = {
                'phase': phase.name,
                'status': status,
                'start_time': start_time,
                'end_time': datetime.now(),
                'error': f'Timeout after {phase.timeout} seconds'
            }
        
        except Exception as e:
            status = 'error'
            logger.error(f"💥 {phase.name} error: {e}")
            phase_result = {
                'phase': phase.name,
                'status': status,
                'start_time': start_time,
                'end_time': datetime.now(),
                'error': str(e)
            }
        
        # Update orchestration record
        self.db.orchestration_runs.update_one(
            {'analysis_id': self.analysis_id},
            {'$push': {'phases': phase_result}}
        )
        
        return phase_result
    
    def _fallback_execution(self, phase: PhaseConfig) -> Dict:
        """
        Fallback execution when phase script doesn't exist
        """
        logger.info(f"Running fallback for {phase.name}")
        
        # Simple fallback logic
        if phase.name == "PHASE_1_AST":
            # Count files as simple AST
            repo_path = Path(self.config['repository_path'])
            js_files = list(repo_path.rglob("*.js")) + list(repo_path.rglob("*.jsx"))
            js_files = [f for f in js_files if 'node_modules' not in str(f)]
            
            for f in js_files[:10]:  # Process first 10
                self.db[phase.output_collection].insert_one({
                    'analysis_id': self.analysis_id,
                    'file_path': str(f.relative_to(repo_path)),
                    'phase': phase.name,
                    'timestamp': datetime.now()
                })
            
            return {
                'phase': phase.name,
                'status': 'completed_fallback',
                'files_processed': min(10, len(js_files))
            }
        
        return {
            'phase': phase.name,
            'status': 'skipped',
            'reason': 'No implementation'
        }
    
    def run_orchestration(self, phases_to_run: Optional[List[str]] = None) -> Dict:
        """
        Run the complete orchestrated analysis
        
        Args:
            phases_to_run: Optional list of phase names to run. If None, runs all.
        """
        logger.info(f"{'='*60}")
        logger.info(f"Starting Orchestrated Analysis")
        logger.info(f"Analysis ID: {self.analysis_id}")
        logger.info(f"Repository: {self.config['repository_path']}")
        logger.info(f"{'='*60}")
        
        # Update status to running
        self.db.orchestration_runs.update_one(
            {'analysis_id': self.analysis_id},
            {'$set': {'status': 'running'}}
        )
        
        results = {
            'analysis_id': self.analysis_id,
            'phases': []
        }
        
        # Execute phases
        for phase in self.phases:
            if phases_to_run and phase.name not in phases_to_run:
                logger.info(f"Skipping {phase.name} (not in phases_to_run)")
                continue
            
            phase_result = self.execute_phase(phase)
            results['phases'].append(phase_result)
            
            # Stop if required phase failed
            if phase.required and phase_result['status'] in ['failed', 'error', 'timeout']:
                logger.error(f"Required phase {phase.name} failed, stopping orchestration")
                break
        
        # Calculate final status
        statuses = [p['status'] for p in results['phases']]
        if 'failed' in statuses or 'error' in statuses:
            final_status = 'failed'
        elif 'timeout' in statuses:
            final_status = 'partial'
        elif all(s in ['completed', 'completed_fallback'] for s in statuses):
            final_status = 'completed'
        else:
            final_status = 'partial'
        
        # Update final status
        self.db.orchestration_runs.update_one(
            {'analysis_id': self.analysis_id},
            {'$set': {
                'status': final_status,
                'completed_at': datetime.now()
            }}
        )
        
        # Generate summary
        results['summary'] = self._generate_summary()
        
        logger.info(f"{'='*60}")
        logger.info(f"Orchestration {final_status.upper()}")
        logger.info(f"{'='*60}")
        
        return results
    
    def _generate_summary(self) -> Dict:
        """Generate execution summary"""
        summary = {
            'total_documents': {},
            'execution_time': {},
            'status_by_phase': {}
        }
        
        # Get counts from collections
        for phase in self.phases:
            count = self.db[phase.output_collection].count_documents({
                'analysis_id': self.analysis_id
            })
            summary['total_documents'][phase.name] = count
        
        # Get orchestration record
        record = self.db.orchestration_runs.find_one({'analysis_id': self.analysis_id})
        
        if record and 'phases' in record:
            for phase_result in record['phases']:
                phase_name = phase_result['phase']
                summary['status_by_phase'][phase_name] = phase_result['status']
                if 'duration_seconds' in phase_result:
                    summary['execution_time'][phase_name] = f"{phase_result['duration_seconds']:.2f}s"
        
        return summary
    
    def get_status(self) -> Dict:
        """Get current orchestration status"""
        record = self.db.orchestration_runs.find_one({'analysis_id': self.analysis_id})
        if record:
            return {
                'analysis_id': self.analysis_id,
                'status': record['status'],
                'phases_completed': len(record.get('phases', [])),
                'total_phases': len(self.phases)
            }
        return {'status': 'not_found'}


def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(description='MCP-RAG System Orchestrator')
    parser.add_argument('--config', default='config.yaml', help='Configuration file')
    parser.add_argument('--phases', nargs='+', help='Specific phases to run')
    parser.add_argument('--status', action='store_true', help='Check status only')
    
    args = parser.parse_args()
    
    orchestrator = MCP_RAG_Orchestrator(args.config)
    
    if args.status:
        status = orchestrator.get_status()
        print(json.dumps(status, indent=2))
    else:
        results = orchestrator.run_orchestration(args.phases)
        
        # Save results
        output_file = f"orchestration_results_{orchestrator.analysis_id}.json"
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"\n📊 ORCHESTRATION SUMMARY")
        print(f"{'='*40}")
        print(json.dumps(results['summary'], indent=2))
        print(f"{'='*40}")
        print(f"Results saved to: {output_file}")


if __name__ == "__main__":
    main()