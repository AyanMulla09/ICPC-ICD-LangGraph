"""
LangGraph Multi-Agent System for ICPC→ICD Mapping

6 Agents:
1. SemanticAnalyzer - Understands ICPC code meanings
2. SearchAgent - Finds ICD-10 candidates
3. ValidationAgent - Validates mapping quality
4. ReflectionAgent - Self-critique and reasoning
5. ExplanationAgent - Generates explanation + confidence
6. OrchestratorAgent - Coordinates all agents
"""

import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
import json

logger = logging.getLogger(__name__)


@dataclass
class AgentState:
    """Shared state across agents"""
    icpc_code: str
    icpc_details: Optional[Dict] = None
    search_query: Optional[str] = None
    candidates: List[Dict] = field(default_factory=list)
    top_candidate: Optional[Dict] = None
    validation_scores: Dict[str, float] = field(default_factory=dict)
    reflection: Optional[str] = None
    explanation: Optional[str] = None
    confidence_score: float = 0.0
    reasoning_trace: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)


class SemanticAnalyzer:
    """Agent 1: Understands what ICPC code means"""
    
    def __init__(self, search_tool, llm_tool):
        """Initialize analyzer"""
        self.search = search_tool
        self.llm = llm_tool
        self.name = "SemanticAnalyzer"
    
    def analyze(self, state: AgentState) -> AgentState:
        """Analyze ICPC code semantics"""
        try:
            logger.info(f"[{self.name}] Analyzing ICPC code: {state.icpc_code}")
            
            # Get code details
            details = self.search.get_code_details(state.icpc_code, "icpc-2")
            if not details:
                state.errors.append(f"ICPC code not found: {state.icpc_code}")
                return state
            
            state.icpc_details = details
            
            # Build comprehensive clinical context
            code_info = f"""
ICPC-2 Code: {state.icpc_code}
Title: {details.get('preferred_term', 'N/A')}
Description: {details.get('full_text', 'N/A')}
Short Title: {details.get('short_title', 'N/A')}
"""
            
            # Use LLM to understand the clinical meaning
            prompt = f"""Based on this ICPC-2 clinical code information:
{code_info}

Provide a concise clinical interpretation identifying:
1. Main clinical problem or symptom
2. Typical patient presentation
3. Key diagnostic features

Keep response to 3-4 sentences and be specific to this code."""
            
            meaning = self.llm.call(prompt, temperature=0.1)
            if meaning:
                state.reasoning_trace.append(f"Clinical meaning: {meaning[:200]}")
            
            logger.info(f"[{self.name}]  Code analyzed")
            return state
            
        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state.errors.append(str(e))
            return state


class SearchAgent:
    """Agent 2: Searches for ICD-10 candidates"""
    
    def __init__(self, search_tool):
        """Initialize searcher"""
        self.search = search_tool
        self.name = "SearchAgent"
    
    def search_candidates(self, state: AgentState) -> AgentState:
        """Find ICD-10 candidates"""
        try:
            logger.info(f"[{self.name}] Searching for ICD-10 candidates")
            
            if not state.icpc_details:
                state.errors.append("No ICPC details available")
                return state
            
            # Build search query
            query_parts = [
                state.icpc_details.get('preferred_term', ''),
                state.icpc_details.get('short_title', ''),
                state.icpc_details.get('full_text', '')
            ]
            search_query = ' '.join([p for p in query_parts if p])
            state.search_query = search_query
            
            # Hybrid search
            candidates = self.search.hybrid_search(search_query, "icd-10", top_k=10)
            state.candidates = candidates[:10]
            
            logger.info(f"[{self.name}]  Found {len(state.candidates)} candidates")
            state.reasoning_trace.append(f"Found {len(state.candidates)} ICD-10 candidates")
            
            return state
            
        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state.errors.append(str(e))
            return state


class ValidationAgent:
    """Agent 3: Validates mapping quality"""
    
    def __init__(self, search_tool, validation_tool):
        """Initialize validator"""
        self.search = search_tool
        self.validation = validation_tool
        self.name = "ValidationAgent"
    
    def validate(self, state: AgentState) -> AgentState:
        """Validate top candidate"""
        try:
            logger.info(f"[{self.name}] Validating candidates")
            
            if not state.candidates or not state.icpc_details:
                state.errors.append("No candidates to validate")
                return state
            
            # Score each candidate
            for candidate in state.candidates:
                icpc_text = state.icpc_details.get('full_text', '')
                icd_text = candidate.get('full_text', '')
                
                semantic_compat = self.validation.semantic_compatibility(
                    icpc_text, icd_text, self.search.model
                )
                
                state.validation_scores[candidate['code']] = semantic_compat
            
            # Select best validated candidate
            if state.validation_scores:
                best_code = max(state.validation_scores.items(), 
                              key=lambda x: x[1])[0]
                state.top_candidate = next(
                    (c for c in state.candidates if c['code'] == best_code),
                    state.candidates[0]
                )
                
                logger.info(f"[{self.name}]  Selected: {best_code}")
                state.reasoning_trace.append(f"Validation selected: {best_code}")
            
            return state
            
        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state.errors.append(str(e))
            return state


class ReflectionAgent:
    """Agent 4: Self-critique and reasoning"""
    
    def __init__(self, search_tool, llm_tool):
        """Initialize reflection agent"""
        self.search = search_tool
        self.llm = llm_tool
        self.name = "ReflectionAgent"
    
    def reflect(self, state: AgentState) -> AgentState:
        """Reflect on the mapping"""
        try:
            logger.info(f"[{self.name}] Reflecting on mapping")
            
            if not state.top_candidate or not state.icpc_details:
                return state
            
            # Build comprehensive reflection prompt with actual code data
            prompt = f"""You are a medical coding auditor. Critically evaluate this code mapping:

SOURCE (ICPC-2):
Code: {state.icpc_code}
Title: {state.icpc_details.get('preferred_term', 'N/A')}
Description: {state.icpc_details.get('full_text', 'N/A')}

TARGET (ICD-10):
Code: {state.top_candidate['code']}
Title: {state.top_candidate.get('preferred_term', 'N/A')}
Description: {state.top_candidate.get('full_text', 'N/A')}

Analyze whether the ICD-10 code truly captures the ICPC condition:
1. Do they describe the same clinical problem?
2. Is the scope/specificity appropriate?
3. Are there important clinical differences?

Respond with: YES/PARTIAL/NO 
Then provide 1-2 sentences of clinical reasoning based on the actual code descriptions."""
            
            reflection = self.llm.call(prompt, temperature=0.3)
            if reflection:
                state.reflection = reflection
                state.reasoning_trace.append(f"Reflection: {reflection}")
                logger.info(f"[{self.name}]  Reflection complete")
            
            return state
            
        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state.errors.append(str(e))
            return state


class ExplanationAgent:
    """Agent 5: Generates explanation & confidence"""
    
    def __init__(self, llm_tool, validation_tool):
        """Initialize explanation agent"""
        self.llm = llm_tool
        self.validation = validation_tool
        self.name = "ExplanationAgent"
    
    def explain(self, state: AgentState) -> AgentState:
        """Generate explanation and confidence"""
        try:
            logger.info(f"[{self.name}] Generating explanation")
            
            if not state.top_candidate or not state.icpc_details:
                state.errors.append("No candidate to explain")
                return state
            
            # Build detailed context with actual code information
            icpc_info = f"""ICPC-2 Code: {state.icpc_code}
Title: {state.icpc_details.get('preferred_term', 'N/A')}
Full Description: {state.icpc_details.get('full_text', 'N/A')}"""
            
            icd_info = f"""ICD-10 Code: {state.top_candidate['code']}
Title: {state.top_candidate.get('preferred_term', 'N/A')}
Full Description: {state.top_candidate.get('full_text', 'N/A')}"""
            
            # Generate explanation with concrete code data
            prompt = f"""You are a medical coding expert. Explain the mapping between these medical codes:

{icpc_info}

Maps to:

{icd_info}

Provide a concise clinical explanation (2-3 sentences) that:
1. Identifies the shared clinical condition
2. Explains why the ICD-10 code is appropriate for this ICPC code
3. Notes any clinical nuances or scope differences

Be specific and reference actual clinical features from the code descriptions."""
            
            explanation = self.llm.call(prompt, temperature=0.2)
            if not explanation or "can't assist" in explanation.lower() or "unable to" in explanation.lower():
                # Fallback: create explanation from code details
                explanation = f"ICD-10 {state.top_candidate['code']} ({state.top_candidate.get('preferred_term', 'N/A')}) maps to ICPC {state.icpc_code} ({state.icpc_details.get('preferred_term', 'N/A')}) based on semantic similarity and clinical alignment in the indexed data."
            
            state.explanation = explanation
            
            # Calculate confidence
            semantic_score = state.candidates[0].get('_score', 0.5) if state.candidates else 0.5
            validation_score = state.validation_scores.get(
                state.top_candidate['code'], 0.5
            )
            llm_confidence = 0.8 if "YES" in (state.reflection or "").upper() else 0.6
            
            state.confidence_score = self.validation.calculate_confidence(
                semantic_score, validation_score, llm_confidence,
                icpc_code=state.icpc_code, icd_code=state.top_candidate['code']
            )
            
            logger.info(f"[{self.name}]  Confidence: {state.confidence_score:.2f}")
            state.reasoning_trace.append(f"Confidence score: {state.confidence_score:.2f}")
            
            return state
            
        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state.errors.append(str(e))
            return state


class OrchestratorAgent:
    """Agent 6: Coordinates all agents"""
    
    def __init__(self, agents: Dict[str, Any]):
        """Initialize orchestrator"""
        self.agents = agents
        self.name = "OrchestratorAgent"
    
    def orchestrate(self, icpc_code: str) -> AgentState:
        """Run full pipeline"""
        logger.info(f"[{self.name}] Starting orchestration for {icpc_code}")
        
        state = AgentState(icpc_code=icpc_code)
        
        # Run agents in sequence
        pipeline = [
            ("semantic_analyzer", self.agents["semantic_analyzer"].analyze),
            ("search_agent", self.agents["search_agent"].search_candidates),
            ("validation_agent", self.agents["validation_agent"].validate),
            ("reflection_agent", self.agents["reflection_agent"].reflect),
            ("explanation_agent", self.agents["explanation_agent"].explain),
        ]
        
        for step_name, agent_fn in pipeline:
            logger.info(f"[{self.name}] Running step: {step_name}")
            state = agent_fn(state)
            
            if state.errors:
                logger.warning(f"[{self.name}] Errors in {step_name}: {state.errors[-1]}")
        
        logger.info(f"[{self.name}] Orchestration complete")
        return state
