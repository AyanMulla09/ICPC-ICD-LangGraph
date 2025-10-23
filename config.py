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

# Ollama API path (used by LLM client when calling the local Ollama HTTP API)
OLLAMA_API_GENERATE_PATH = "/api/generate"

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

# ============================================================================
# ICPC / ICD classification mappings
# ============================================================================
# Simple ICPC letter -> chapter mapping (source: provided table)
ICPC_LETTER_TO_CHAPTER = {
	"A": "General and Unspecified",
	"B": "Blood and Immune",
	"D": "Digestive System",
	"F": "Eye",
	"H": "Ear",
	"K": "Circulatory System",
	"L": "Musculoskeletal System",
	"N": "Neurological",
	"P": "Psychological",
	"R": "Respiratory System",
	"S": "Skin",
	"T": "Endocrine/Metabolic/Nutritional",
	"U": "Urological",
	"W": "Pregnancy/Childbearing",
	"X": "Female Genital/Breast",
	"Y": "Male Genital",
	"Z": "Social Problems"
}

# ICD-10 letter-range -> chapter mapping (simplified)
# We'll store as tuples of (start_letter, end_letter, chapter_name)
ICD_LETTER_RANGES = [
	("A", "B", "Certain infectious and parasitic diseases"),
	("C", "D", "Neoplasms"),
	("D", "D", "Blood and immune (D50–D89)"),
	("E", "E", "Endocrine, nutritional and metabolic diseases"),
	("F", "F", "Mental and behavioral disorders"),
	("G", "G", "Diseases of the nervous system"),
	("H", "H", "Eye and ear (H00–H95)"),
	("I", "I", "Diseases of the circulatory system"),
	("J", "J", "Diseases of the respiratory system"),
	("K", "K", "Diseases of the digestive system"),
	("L", "L", "Diseases of the skin and subcutaneous tissue"),
	("M", "M", "Musculoskeletal system and connective tissue"),
	("N", "N", "Genitourinary system"),
	("O", "O", "Pregnancy, childbirth and the puerperium"),
	("P", "P", "Certain conditions originating in the perinatal period"),
	("Q", "Q", "Congenital malformations"),
	("R", "R", "Symptoms, signs and abnormal findings"),
	("S", "T", "Injury and poisoning"),
	("V", "Y", "External causes / external morbidity"),
	("Z", "Z", "Factors influencing health status and contact with health services"),
	("U", "U", "Codes for special purposes")
]

# Classification boost applied when ICPC and ICD chapters match
CLASSIFICATION_WEIGHT = 0.10

# Display scoring weights for presenting alternative candidates
DISPLAY_VAL_WEIGHT = 0.6
DISPLAY_COMBINED_WEIGHT = 0.4

