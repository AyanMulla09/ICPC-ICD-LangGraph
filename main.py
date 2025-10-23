"""
Main entry point for LangGraph Multi-Agent ICPC->ICD Mapping System
"""

import logging
import sys
from pathlib import Path

from config import (
    ES_HOST, ES_PORT, OLLAMA_URL, OLLAMA_MODEL, 
    EMBEDDING_MODEL, LLM_TEMPERATURE, LLM_MAX_TOKENS, LLM_TIMEOUT
)
from indexing import EmbeddingModel, ElasticsearchManager
from tools import SearchTool, LLMTool, ValidationTool
from agents import (
    SemanticAnalyzer, SearchAgent, ValidationAgent,
    ReflectionAgent, ExplanationAgent, OrchestratorAgent
)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ICPCtoICDSystem:
    """Main system coordinator"""
    
    def __init__(self):
        """Initialize the system"""
        logger.info("Initializing ICPC→ICD LangGraph Multi-Agent System...")
        
        # Initialize Elasticsearch
        try:
            self.es_manager = ElasticsearchManager(ES_HOST, ES_PORT)
            logger.info(" Elasticsearch initialized")
        except Exception as e:
            logger.error(f" Elasticsearch initialization failed: {e}")
            raise
        
        # Initialize embedding model
        try:
            self.embedding_model = EmbeddingModel(EMBEDDING_MODEL)
            logger.info(" Embedding model initialized")
        except Exception as e:
            logger.error(f" Embedding model initialization failed: {e}")
            raise
        
        # Initialize tools
        from elasticsearch import Elasticsearch
        es_client = Elasticsearch([f"http://{ES_HOST}:{ES_PORT}"],
                                 api_key=None, basic_auth=None,
                                 headers={"Accept": "application/json"})
        
        self.search_tool = SearchTool(es_client, self.embedding_model.model)
        self.llm_tool = LLMTool(OLLAMA_URL, OLLAMA_MODEL, 
                               LLM_TEMPERATURE, LLM_MAX_TOKENS, LLM_TIMEOUT)
        self.validation_tool = ValidationTool()
        
        logger.info(" Tools initialized")
        
        # Initialize agents
        agents = {
            "semantic_analyzer": SemanticAnalyzer(self.search_tool, self.llm_tool),
            "search_agent": SearchAgent(self.search_tool),
            "validation_agent": ValidationAgent(self.search_tool, self.validation_tool),
            "reflection_agent": ReflectionAgent(self.search_tool, self.llm_tool),
            "explanation_agent": ExplanationAgent(self.llm_tool, self.validation_tool),
        }
        
        self.orchestrator = OrchestratorAgent(agents)
        logger.info(" All agents initialized")
        logger.info(" System ready!")
    
    def map_code(self, icpc_code: str) -> dict:
        """Map an ICPC code to ICD-10"""
        logger.info(f"\n{'='*80}")
        logger.info(f"Mapping ICPC code: {icpc_code}")
        logger.info(f"{'='*80}")
        
        state = self.orchestrator.orchestrate(icpc_code)
        
        # Get classification information
        classification_info = {}
        if state.top_candidate:
            classification_info = self.validation_tool.get_classification_info(
                icpc_code, state.top_candidate['code']
            )
        
        # Format result
        result = {
            "icpc_code": icpc_code,
            "icd_code": state.top_candidate['code'] if state.top_candidate else None,
            "icd_description": state.top_candidate.get('short_description', '') 
                             if state.top_candidate else None,
            "confidence": state.confidence_score,
            "explanation": state.explanation,
            "classification_info": classification_info,
            "candidates": [
                {
                    "code": c['code'],
                    "description": c.get('short_description', ''),
                    "score": c.get('combined_score', 0)
                }
                for c in state.candidates[:5]
            ],
            "reasoning": state.reasoning_trace,
            "errors": state.errors
        }
        
        # Print result
        self._print_result(result)
        
        return result
    
    def _print_result(self, result: dict):
        """Pretty print result"""
        print("\n" + "="*80)
        print(f"Mapping Result for {result['icpc_code']}")
        print("="*80)
        
        if result.get('errors'):
            print(f"  Errors: {result['errors']}")
            return
        
        # Print classification information
        if result.get('classification_info'):
            class_info = result['classification_info']
            print(f"\nClassifications:")
            print(f"  ICPC ({class_info['icpc_code']}): {class_info['icpc_classification']}")
            print(f"  ICD-10 ({class_info['icd_code']}): {class_info['icd_classification']}")
            if class_info.get('classification_match'):
                print(f"   Classifications match (confidence boost applied)")
        
        print(f"\nPrimary Match: {result['icd_code']}")
        print(f"   Description:  {result['icd_description']}")
        print(f"   Confidence:   {result['confidence']:.2%}")
        print(f"\nExplanation: {result['explanation']}")
        
        if result.get('candidates'):
            # Filter out the primary match from alternatives
            alternatives = [c for c in result['candidates'] if c['code'] != result['icd_code']]
            if alternatives:
                print(f"\nAlternative Candidates:")
                for i, cand in enumerate(alternatives, 1):
                    print(f"  {i}. {cand['code']}: {cand['description'][:50]}... (score: {cand['score']:.2f})")
        
        print("="*80 + "\n")


def main():
    """Main entry point"""
    try:
        # Initialize system
        system = ICPCtoICDSystem()
        
        print("\n" + "="*80)
        print("ICPC->ICD LangGraph Multi-Agent Mapping System")
        print("="*80)
        print("\nEnter ICPC codes to map (one per line, or 'quit' to exit)")
        print("Example ICPC codes: R05, D02, A01, P02, L01, K01, etc.")
        print("-"*80)
        
        while True:
            icpc_code = input("\nEnter ICPC code: ").strip().upper()
            
            if icpc_code.lower() == 'quit' or icpc_code == '':
                print("Exiting...")
                break
            
            # Validate ICPC code format (letter followed by digits)
            if not (len(icpc_code) >= 2 and icpc_code[0].isalpha() and icpc_code[1:].replace('.', '').isdigit()):
                print(f"Invalid ICPC code format: {icpc_code}. Expected format like 'R05' or 'A01'")
                continue
            
            result = system.map_code(icpc_code)
            
    except KeyboardInterrupt:
        logger.info("\nShutdown requested")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
