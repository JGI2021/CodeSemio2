#!/usr/bin/env python3
"""
Add Error Handling Semantics to OWL Ontology and RAG System
Complete error handling flow from Rosetta ETL
"""

import logging
import json
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, URIRef
from rdflib.namespace import XSD
from sentence_transformers import SentenceTransformer
from pymongo import MongoClient
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ErrorHandlingEnhancer:
    """Add error handling semantics to ontology and RAG"""
    
    def __init__(self, owl_path: str, mongo_uri: str = None):
        # Load existing ontology
        logger.info(f"Loading ontology from: {owl_path}")
        self.graph = Graph()
        self.graph.parse(owl_path, format="xml")
        
        # Define namespaces
        self.ROSETTA = Namespace("http://codesemio.com/ontology/rosetta-etl#")
        self.ERROR = Namespace("http://codesemio.com/ontology/error-handling#")
        self.LOG = Namespace("http://codesemio.com/ontology/logging#")
        
        # Bind prefixes
        self.graph.bind("rosetta", self.ROSETTA)
        self.graph.bind("error", self.ERROR)
        self.graph.bind("log", self.LOG)
        self.graph.bind("owl", OWL)
        self.graph.bind("rdfs", RDFS)
        
        # Initialize embeddings model for RAG
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        
        # MongoDB connection for RAG
        if mongo_uri:
            self.mongo_client = MongoClient(mongo_uri)
            self.rag_db = self.mongo_client['semantic_analysis_db']
            self.rag_collection = self.rag_db['error_handling_semantics']
        else:
            self.mongo_client = None
    
    def add_error_classes(self):
        """Add error handling classes to ontology"""
        logger.info("Adding error handling classes...")
        
        # Main Error class
        error_class = self.ERROR.Error
        self.graph.add((error_class, RDF.type, OWL.Class))
        self.graph.add((error_class, RDFS.label, Literal("Error")))
        self.graph.add((error_class, RDFS.comment, 
                       Literal("Base class for all error types in Rosetta ETL")))
        
        # Error types
        error_types = {
            'ControlledError': {
                'description': 'Errors with httpCode that are handled gracefully',
                'example': 'ERR_MISSING_PARAMS, ERR_NOT_FOUND',
                'httpCodes': [400, 401, 403, 404]
            },
            'UnknownException': {
                'description': 'Unexpected errors without specific handling',
                'example': 'UNKNOWN_EXCEPTION',
                'httpCodes': [500]
            },
            'ValidationError': {
                'description': 'Data validation errors',
                'example': 'ERR_INVALID_OBJECTID, ERR_MISSING_PARAM',
                'httpCodes': [400]
            },
            'AuthenticationError': {
                'description': 'Authentication and authorization errors',
                'example': 'ERR_UNAUTHORIZED, ERR_NO_TOKEN',
                'httpCodes': [401, 403]
            },
            'DatabaseError': {
                'description': 'Database connection and query errors',
                'example': 'ERR_DB_CONNECTION, ERR_QUERY_FAILED',
                'httpCodes': [500]
            },
            'ProcessExecutionError': {
                'description': 'Errors during process execution',
                'example': 'ERR_PROCESS_FAILED, ERR_NODE_EXECUTION',
                'httpCodes': [500]
            },
            'TransformationError': {
                'description': 'Errors in data transformation',
                'example': 'ERR_TRANSFORM_FAILED, ERR_MAPPING_ERROR',
                'httpCodes': [500]
            },
            'FileSystemError': {
                'description': 'File operations errors',
                'example': 'ERR_FILE_NOT_FOUND, ERR_WRITE_FAILED',
                'httpCodes': [500]
            },
            'NetworkError': {
                'description': 'Network and API communication errors',
                'example': 'ERR_PERFORMING_REQUEST, ERR_TIMEOUT',
                'httpCodes': [502, 503, 504]
            }
        }
        
        added = 3  # Base Error class
        
        for error_type, info in error_types.items():
            uri = self.ERROR[error_type]
            self.graph.add((uri, RDF.type, OWL.Class))
            self.graph.add((uri, RDFS.subClassOf, error_class))
            self.graph.add((uri, RDFS.label, Literal(error_type)))
            self.graph.add((uri, RDFS.comment, Literal(info['description'])))
            
            # Add examples and HTTP codes
            self.graph.add((uri, self.ERROR.exampleCode, Literal(info['example'])))
            for code in info['httpCodes']:
                self.graph.add((uri, self.ERROR.httpCode, Literal(code, datatype=XSD.integer)))
            
            added += 5 + len(info['httpCodes'])
        
        logger.info(f"Added {added} error class triples")
        return added
    
    def add_error_handler_components(self):
        """Add error handler components"""
        logger.info("Adding error handler components...")
        
        # Error Handler class
        handler_class = self.ERROR.ErrorHandler
        self.graph.add((handler_class, RDF.type, OWL.Class))
        self.graph.add((handler_class, RDFS.label, Literal("Error Handler")))
        self.graph.add((handler_class, RDFS.comment, 
                       Literal("Component that handles errors in Rosetta")))
        
        # Handler components
        components = {
            'CommonFuncsHandler': {
                'description': 'Main error handler in commonFuncs.js',
                'methods': ['handleException', 'handleControlledError', 'respond'],
                'location': 'back/commonFuncs.js'
            },
            'ControllerErrorHandler': {
                'description': 'Error handling in controller try-catch blocks',
                'methods': ['catch', 'finally'],
                'location': 'back/controllers/*.js'
            },
            'ProcessExecutionHandler': {
                'description': 'Error handling during process execution',
                'methods': ['handleProcessError', 'rollback'],
                'location': 'back/models/processNodeLogic/common.js'
            },
            'ValidationHandler': {
                'description': 'Parameter and data validation',
                'methods': ['checkParams', 'validateObjectId', 'checkObjectStructure'],
                'location': 'back/commonFuncs.js'
            },
            'LoggingHandler': {
                'description': 'Error logging and tracking',
                'methods': ['logError', 'logException', 'createLog'],
                'location': 'back/commonFuncs.js'
            }
        }
        
        added = 3  # Handler class
        
        for comp_name, info in components.items():
            uri = self.ERROR[comp_name]
            self.graph.add((uri, RDF.type, handler_class))
            self.graph.add((uri, RDFS.label, Literal(comp_name)))
            self.graph.add((uri, RDFS.comment, Literal(info['description'])))
            self.graph.add((uri, self.ERROR.location, Literal(info['location'])))
            
            for method in info['methods']:
                self.graph.add((uri, self.ERROR.hasMethod, Literal(method)))
            
            added += 4 + len(info['methods'])
        
        logger.info(f"Added {added} handler component triples")
        return added
    
    def add_error_flow(self):
        """Add error flow semantics"""
        logger.info("Adding error flow semantics...")
        
        # Error Flow class
        flow_class = self.ERROR.ErrorFlow
        self.graph.add((flow_class, RDF.type, OWL.Class))
        self.graph.add((flow_class, RDFS.label, Literal("Error Flow")))
        self.graph.add((flow_class, RDFS.comment, 
                       Literal("Flow of error handling through the system")))
        
        # Flow stages
        flow_stages = {
            'ErrorOccurrence': {
                'description': 'Error occurs in business logic or system operation',
                'order': 1,
                'example': 'Database query fails, validation error, etc.'
            },
            'ErrorCapture': {
                'description': 'Error is caught by try-catch block',
                'order': 2,
                'example': 'catch (err) { ... }'
            },
            'ErrorClassification': {
                'description': 'Error is classified (controlled vs unknown)',
                'order': 3,
                'example': 'if (err.httpCode) { controlled } else { unknown }'
            },
            'ErrorLogging': {
                'description': 'Error is logged to database/console',
                'order': 4,
                'example': 'commonFuncs.logError(err, transactionId)'
            },
            'ErrorResponse': {
                'description': 'Error response sent to client',
                'order': 5,
                'example': 'res.status(httpCode).jsonp(errorBody)'
            },
            'ErrorNotification': {
                'description': 'Optional email/alert notification',
                'order': 6,
                'example': 'sendEmail(admin, subject, errorDetails)'
            }
        }
        
        added = 3  # Flow class
        
        for stage_name, info in flow_stages.items():
            uri = self.ERROR[stage_name]
            self.graph.add((uri, RDF.type, self.ERROR.FlowStage))
            self.graph.add((uri, RDFS.label, Literal(stage_name)))
            self.graph.add((uri, RDFS.comment, Literal(info['description'])))
            self.graph.add((uri, self.ERROR.order, Literal(info['order'], datatype=XSD.integer)))
            self.graph.add((uri, self.ERROR.example, Literal(info['example'])))
            added += 5
        
        logger.info(f"Added {added} error flow triples")
        return added
    
    def add_logging_semantics(self):
        """Add logging system semantics"""
        logger.info("Adding logging semantics...")
        
        # Log class
        log_class = self.LOG.Log
        self.graph.add((log_class, RDF.type, OWL.Class))
        self.graph.add((log_class, RDFS.label, Literal("Log")))
        self.graph.add((log_class, RDFS.comment, 
                       Literal("Log entry in Rosetta system")))
        
        # Log types
        log_types = {
            'ErrorLog': {
                'description': 'Logs for errors and exceptions',
                'severity': 'ERROR',
                'method': 'logError'
            },
            'WarningLog': {
                'description': 'Logs for warnings',
                'severity': 'WARN',
                'method': 'logWarning'
            },
            'InfoLog': {
                'description': 'Informational logs',
                'severity': 'INFO',
                'method': 'logInfo'
            },
            'DebugLog': {
                'description': 'Debug information logs',
                'severity': 'DEBUG',
                'method': 'logDebug'
            },
            'ResponseLog': {
                'description': 'HTTP response logs',
                'severity': 'INFO',
                'method': 'logResponse'
            },
            'ExceptionLog': {
                'description': 'Exception stack trace logs',
                'severity': 'ERROR',
                'method': 'logException'
            }
        }
        
        added = 3  # Log class
        
        for log_type, info in log_types.items():
            uri = self.LOG[log_type]
            self.graph.add((uri, RDF.type, OWL.Class))
            self.graph.add((uri, RDFS.subClassOf, log_class))
            self.graph.add((uri, RDFS.label, Literal(log_type)))
            self.graph.add((uri, RDFS.comment, Literal(info['description'])))
            self.graph.add((uri, self.LOG.severity, Literal(info['severity'])))
            self.graph.add((uri, self.LOG.method, Literal(info['method'])))
            added += 6
        
        # Log properties
        log_properties = {
            'transactionId': 'Unique transaction identifier',
            'sessionId': 'User session identifier',
            'code': 'Error or log code',
            'system': 'System identifier (cerberoSystemId)',
            'type': 'Log type (error, warn, info, debug)',
            'context': 'Execution context (file, function, line)',
            'customInfo': 'Additional custom information',
            'creation': 'Timestamp of log creation'
        }
        
        for prop_name, description in log_properties.items():
            prop_uri = self.LOG[prop_name]
            self.graph.add((prop_uri, RDF.type, OWL.DatatypeProperty))
            self.graph.add((prop_uri, RDFS.label, Literal(prop_name)))
            self.graph.add((prop_uri, RDFS.comment, Literal(description)))
            self.graph.add((prop_uri, RDFS.domain, log_class))
            added += 4
        
        logger.info(f"Added {added} logging triples")
        return added
    
    def add_error_properties(self):
        """Add error-related properties"""
        logger.info("Adding error properties...")
        
        properties = {
            'errorCode': {
                'type': 'DatatypeProperty',
                'description': 'Error code identifier (e.g., ERR_MISSING_PARAMS)',
                'domain': self.ERROR.Error,
                'range': XSD.string
            },
            'httpCode': {
                'type': 'DatatypeProperty',
                'description': 'HTTP status code for the error',
                'domain': self.ERROR.Error,
                'range': XSD.integer
            },
            'additionalInfo': {
                'type': 'DatatypeProperty',
                'description': 'Additional error information',
                'domain': self.ERROR.Error,
                'range': XSD.string
            },
            'stackTrace': {
                'type': 'DatatypeProperty',
                'description': 'Error stack trace',
                'domain': self.ERROR.Error,
                'range': XSD.string
            },
            'handledBy': {
                'type': 'ObjectProperty',
                'description': 'Error handler that processed this error',
                'domain': self.ERROR.Error,
                'range': self.ERROR.ErrorHandler
            },
            'triggeredIn': {
                'type': 'ObjectProperty',
                'description': 'Component where error was triggered',
                'domain': self.ERROR.Error,
                'range': self.ROSETTA.ProcessComponent
            },
            'loggedAs': {
                'type': 'ObjectProperty',
                'description': 'Log entry for this error',
                'domain': self.ERROR.Error,
                'range': self.LOG.Log
            }
        }
        
        added = 0
        for prop_name, prop_info in properties.items():
            prop_uri = self.ERROR[prop_name]
            
            if prop_info['type'] == 'DatatypeProperty':
                self.graph.add((prop_uri, RDF.type, OWL.DatatypeProperty))
            else:
                self.graph.add((prop_uri, RDF.type, OWL.ObjectProperty))
                
            self.graph.add((prop_uri, RDFS.label, Literal(prop_name)))
            self.graph.add((prop_uri, RDFS.comment, Literal(prop_info['description'])))
            self.graph.add((prop_uri, RDFS.domain, prop_info['domain']))
            self.graph.add((prop_uri, RDFS.range, prop_info['range']))
            added += 5
        
        logger.info(f"Added {added} error property triples")
        return added
    
    def generate_rag_documents(self):
        """Generate RAG documents for error handling"""
        logger.info("Generating RAG documents for error handling...")
        
        documents = [
            {
                'id': 'error_handling_overview',
                'text': """
                Error Handling in Rosetta ETL:
                Rosetta uses a centralized error handling system through commonFuncs.js.
                All controllers use try-catch blocks that call commonFuncs.handleException.
                Errors are classified as controlled (with httpCode) or unknown exceptions.
                The system logs all errors with transaction IDs for tracking.
                Stack traces are captured using global properties (__file, __line, __function).
                HTTP responses include error codes and additional information for debugging.
                """,
                'metadata': {
                    'type': 'error_handling',
                    'component': 'commonFuncs',
                    'source': 'code_analysis'
                }
            },
            {
                'id': 'error_flow_pattern',
                'text': """
                Error Flow Pattern:
                1. Error occurs in business logic (database, validation, transformation)
                2. Caught by try-catch in controller: catch (err) { commonFuncs.handleException(req, res, err) }
                3. handleException checks if error is controlled (has httpCode)
                4. Controlled errors use handleControlledError, unknown use 500 status
                5. Error is logged: commonFuncs.logError(err, transactionId)
                6. Response sent to client with error code and details
                7. Optional email notification for critical errors
                """,
                'metadata': {
                    'type': 'error_flow',
                    'component': 'error_handler',
                    'source': 'code_analysis'
                }
            },
            {
                'id': 'error_codes_catalog',
                'text': """
                Common Error Codes in Rosetta:
                - ERR_MISSING_PARAMS: Required parameters missing (400)
                - ERR_NOT_FOUND: Resource not found (404)
                - ERR_UNAUTHORIZED: Authentication failed (401)
                - ERR_NO_TOKEN: No authentication token (401)
                - ERR_INVALID_OBJECTID: Invalid MongoDB ObjectId (400)
                - ERR_DB_CONNECTION: Database connection error (500)
                - ERR_PROCESS_FAILED: Process execution failed (500)
                - ERR_TRANSFORM_FAILED: Transformation error (500)
                - ERR_PERFORMING_REQUEST: External API request failed (502)
                - UNKNOWN_EXCEPTION: Unhandled error (500)
                """,
                'metadata': {
                    'type': 'error_codes',
                    'component': 'error_types',
                    'source': 'code_analysis'
                }
            },
            {
                'id': 'logging_system',
                'text': """
                Logging System:
                Rosetta logs all errors, warnings, and info to MongoDB logs collection.
                Each log entry includes:
                - transactionId: Unique identifier for request tracking
                - type: error, warn, info, debug
                - code: Specific error/event code
                - system: cerberoSystemId from config
                - context: File, function, line number where log originated
                - customInfo: Additional error details and stack traces
                - creation: Timestamp
                Logs are buffered (pendingLogs) and batch inserted for performance.
                Console logging controlled by config.logToStdout flag.
                """,
                'metadata': {
                    'type': 'logging',
                    'component': 'log_system',
                    'source': 'code_analysis'
                }
            },
            {
                'id': 'error_recovery',
                'text': """
                Error Recovery Strategies:
                - Validation errors: Return 400 with specific missing/invalid fields
                - Database errors: Retry with exponential backoff
                - Process execution errors: Rollback incomplete operations
                - Transformation errors: Log detailed mapping failures
                - Network errors: Implement timeouts and retries
                - File system errors: Check permissions and paths
                - Authentication errors: Clear session and redirect to login
                Email notifications sent for critical system errors.
                All errors maintain transaction context for debugging.
                """,
                'metadata': {
                    'type': 'error_recovery',
                    'component': 'recovery_strategy',
                    'source': 'code_analysis'
                }
            },
            {
                'id': 'stack_trace_capture',
                'text': """
                Stack Trace Capture Mechanism:
                Global properties defined in commonFuncs.js:
                - __stack: Captures full stack trace
                - __file: Gets current file name
                - __line: Gets current line number
                - __function: Gets current function name
                Uses Error.prepareStackTrace and Error.captureStackTrace.
                Stack information included in all log entries for debugging.
                Helps identify exact location of errors in codebase.
                Critical for debugging production issues.
                """,
                'metadata': {
                    'type': 'stack_trace',
                    'component': 'debug_tools',
                    'source': 'code_analysis'
                }
            }
        ]
        
        return documents
    
    def save_to_mongodb_rag(self, documents):
        """Save error handling documents to MongoDB for RAG"""
        if not self.mongo_client:
            logger.warning("MongoDB client not initialized, skipping RAG storage")
            return 0
        
        logger.info("Saving to MongoDB RAG collection...")
        
        # Clear existing error handling documents
        self.rag_collection.delete_many({'metadata.type': {'$regex': 'error'}})
        
        # Generate embeddings and save
        saved = 0
        for doc in documents:
            # Generate embedding
            embedding = self.embedder.encode(doc['text'])
            
            # Prepare document for MongoDB
            mongo_doc = {
                '_id': doc['id'],
                'text': doc['text'],
                'embedding': embedding.tolist(),
                'metadata': doc['metadata'],
                'created_at': Path(__file__).stat().st_ctime if Path(__file__).exists() else None
            }
            
            # Insert or update
            self.rag_collection.replace_one(
                {'_id': doc['id']},
                mongo_doc,
                upsert=True
            )
            saved += 1
        
        logger.info(f"Saved {saved} documents to MongoDB RAG")
        return saved
    
    def enhance_ontology(self):
        """Add all error handling enhancements"""
        logger.info("Enhancing ontology with error handling semantics...")
        
        initial_count = len(self.graph)
        total_added = 0
        
        # Add all enhancements
        total_added += self.add_error_classes()
        total_added += self.add_error_handler_components()
        total_added += self.add_error_flow()
        total_added += self.add_logging_semantics()
        total_added += self.add_error_properties()
        
        # Generate and save RAG documents
        documents = self.generate_rag_documents()
        rag_saved = self.save_to_mongodb_rag(documents)
        
        final_count = len(self.graph)
        logger.info(f"Ontology enhanced: {initial_count} -> {final_count} triples (+{total_added})")
        logger.info(f"RAG documents saved: {rag_saved}")
        
        return final_count, rag_saved
    
    def save(self, output_path: str):
        """Save enhanced ontology"""
        logger.info(f"Saving enhanced ontology to: {output_path}")
        self.graph.serialize(destination=output_path, format='xml')
        logger.info(f"Saved {len(self.graph)} triples")


def main():
    """Add error handling semantics to OWL and RAG"""
    print("🔀 ADDING ERROR HANDLING SEMANTICS")
    print("="*60)
    
    # Paths and config
    input_path = "/Users/javiergimeno/entornos/CodeSemio_v2/rosetta_etl_complete_all_collections.owl"
    output_path = "/Users/javiergimeno/entornos/CodeSemio_v2/rosetta_etl_with_error_handling.owl"
    mongo_uri = "mongodb://localhost:27017/"  # Adjust as needed
    
    # Check input exists
    if not Path(input_path).exists():
        print(f"❌ Input ontology not found: {input_path}")
        return
    
    # Create enhancer
    enhancer = ErrorHandlingEnhancer(input_path, mongo_uri)
    
    # Enhance ontology
    final_count, rag_docs = enhancer.enhance_ontology()
    
    # Save enhanced ontology
    enhancer.save(output_path)
    
    print(f"\n✅ Enhanced ontology saved to: {output_path}")
    print(f"   Total triples: {final_count}")
    print(f"   RAG documents: {rag_docs}")
    
    # Also save RAG documents as JSON for reference
    docs = enhancer.generate_rag_documents()
    with open('error_handling_rag_documents.json', 'w') as f:
        json.dump(docs, f, indent=2)
    print(f"   RAG documents also saved to: error_handling_rag_documents.json")


if __name__ == "__main__":
    main()