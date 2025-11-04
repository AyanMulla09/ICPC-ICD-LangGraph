"""
Configuration for LangGraph Multi-Agent ICPC→ICD Mapping System
"""

# ============================================================================
# ELASTICSEARCH CONFIGURATION
# ============================================================================

ES_HOST = "localhost"
ES_PORT = 9200
ES_TIMEOUT = 30

# Index names
ICPC_INDEX = "icpc-2"
ICD_INDEX = "icd-10"

# ============================================================================
# EMBEDDING & SEARCH CONFIGURATION
# ============================================================================

# Embedding model (ALL MINI LM for speed and indexing)
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIM = 384

# Search parameters
SEARCH_TOP_K = 10
SEMANTIC_WEIGHT = 0.6
BM25_WEIGHT = 0.4

# Search score thresholds
MIN_SEMANTIC_SCORE = 0.5
MIN_BM25_SCORE = 0.3

# ============================================================================
# LLM CONFIGURATION (OLLAMA)
# ============================================================================

OLLAMA_URL = "http://localhost:11434"
OLLAMA_MODEL = "llama3.1:8b"

# LLM Parameters
LLM_TEMPERATURE = 0.2
LLM_MAX_TOKENS = 1500
LLM_TIMEOUT = 120

# ============================================================================
# AGENT CONFIGURATION
# ============================================================================

# Number of ICD-10 candidates to consider
CANDIDATE_COUNT = 8

# Confidence thresholds
CONFIDENCE_THRESHOLD_HIGH = 0.85
CONFIDENCE_THRESHOLD_MEDIUM = 0.70
CONFIDENCE_THRESHOLD_LOW = 0.50

# Reflection settings
ENABLE_REFLECTION = True
REFLECTION_DEPTH = 2  # Number of reflection iterations

# ============================================================================
# VALIDATION CONFIGURATION
# ============================================================================

# Enable validation agent
ENABLE_VALIDATION = True

# Validation score threshold (0-1)
VALIDATION_THRESHOLD = 0.65

# Auto-flag for review if uncertain
AUTO_FLAG_UNCERTAIN = True
UNCERTAINTY_THRESHOLD = 0.75

# ============================================================================
# BATCH PROCESSING
# ============================================================================

BATCH_SIZE = 10
BATCH_DELAY = 0.5

# ============================================================================
# LOGGING
# ============================================================================

LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
