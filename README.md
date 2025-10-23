# ICPC-2 to ICD-10 Intelligent Code Mapping System

An intelligent multi-agent system that maps ICPC-2 (International Classification of Primary Care) codes to ICD-10 (International Classification of Diseases) codes using hybrid search, LLM reasoning, and confidence scoring.

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## Overview

This project implements a six-agent orchestration pipeline to translate between two medical coding systems. Rather than simple keyword matching, each mapping is validated via semantic understanding, hybrid retrieval, and LLM-based reasoning to produce explainable, high-confidence results.

Why it matters: converting codes between ICPC-2 (common in primary care) and ICD-10 (widely used for billing, analytics, and hospital systems) is tedious and error-prone. This system automates the task and justifies its choices.

## Features

- Multi-agent reasoning pipeline (analysis, search, validation, reflection, explanation, orchestration)
- Hybrid retrieval (semantic vectors + BM25 text search)
- LLM-powered clinical interpretation and self-critique
- Confidence scoring with classification-alignment bonus
- Ranked alternative ICD-10 candidates with scores
- Transparent reasoning trace for auditability

## Architecture

High-level flow:

```
ICPC Code → SemanticAnalyzer → SearchAgent → ValidationAgent → ReflectionAgent → ExplanationAgent → Result
                                  OrchestratorAgent manages state
```

Key components:

- Embeddings: sentence-transformers/all-MiniLM-L6-v2 (384-dim) for fast, accurate semantic search
- Search: Elasticsearch 8.x with dense-vector and BM25 retrieval
- LLM: Ollama (e.g., llama3.1:8b) for clinical understanding and reflection
- Orchestration: explicit agent pipeline (see `agents.py`)

## Requirements

- Python 3.9+
- Elasticsearch 8.x reachable at the address configured in `config.py`
- Ollama running locally (or reachable at `OLLAMA_URL`)

## Installation (Windows PowerShell)

```powershell
# Clone
git clone https://github.com/your-username/ICPC-ICD-LangGraph.git
cd ICPC-ICD-LangGraph

# Create and activate venv
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Ensure Elasticsearch is running (example with Docker)


# Ensure Ollama is running and model available
ollama serve
ollama pull llama3.1:8b

# Index ICPC-2 and ICD-10 datasets into Elasticsearch (one-time)
python index_icpc_icd.py

# Run the interactive mapper
python main.py
```

## Configuration

Edit `config.py` to match your environment:

```python
ES_HOST = "localhost"
ES_PORT = 9200

OLLAMA_URL = "http://localhost:11434"
OLLAMA_MODEL = "llama3.1:8b"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

LLM_TEMPERATURE = 0.2
LLM_MAX_TOKENS = 1500
LLM_TIMEOUT = 120
```

## Usage

Programmatic example:

```python
from main import ICPCtoICDSystem

system = ICPCtoICDSystem()
result = system.map_code("R05")  # ICPC-2: Cough

print(result["icd_code"], result["confidence"], result["explanation"])
```

CLI example:

```powershell
python main.py
# When prompted, enter ICPC codes like: R05, D02, K01
```

## Example Output

```
================================================================================
Mapping Result for R05
================================================================================

Classifications:
  ICPC (R05): Respiratory
  ICD-10 (R053): Symptoms

Primary Match: R053
  Description:  Chronic cough
  Confidence:   70.49%

Explanation: The ICPC-2 code R05 (Cough) maps to ICD-10 R053 (Chronic cough).
This mapping focuses on persistent cough presentation and clinical relevance.

Alternative Candidates:
  1. R05.3: Chronic cough... (score: 0.88)
  2. R059: Cough, unspecified... (score: 0.82)
  3. R054: Cough syncope... (score: 0.78)
  4. R10829: Epigastric tenderness... (score: 0.71)
  5. R10816: Abdominal tenderness... (score: 0.68)

================================================================================
```

## Result Schema

The `map_code` method returns a dictionary shaped like:

```json
{
  "icpc_code": "R05",
  "icd_code": "R05.3",
  "icd_description": "Chronic cough",
  "confidence": 0.7049,
  "explanation": "...",
  "classification_info": {
    "icpc_code": "R05",
    "icpc_classification": "Respiratory",
    "icd_code": "R05.3",
    "icd_classification": "Symptoms",
    "classification_match": true
  },
  "candidates": [{ "code": "R05.3", "description": "Chronic cough", "score": 0.88 }],
  "reasoning": ["Found 10 ICD-10 candidates", "Validation selected: R05.3", "Confidence score: 0.70"],
  "errors": []
}
```

## Project Structure

```
.
 agents.py              # Agent implementations
 config.py              # Configuration variables
 indexing.py            # ES index schemas and data loaders
 index_icpc_icd.py      # Script to index ICPC-2 and ICD-10
 main.py                # Entry point (interactive CLI + printing)
 tools.py               # Search/LLM/validation tooling
 tests/                 # Unit tests
    test_confidence.py
    test_dataloader.py
    test_dedup.py
 requirements.txt       # Python dependencies
 README.md
```

## Testing

```powershell
python -m pytest tests -v
```

## Troubleshooting

- Elasticsearch connection issues: ensure ES is running and accessible at `ES_HOST:ES_PORT`.
- Ollama model issues: run `ollama serve` and `ollama pull llama3.1:8b`.
- Embedding dimension mismatch: delete and recreate indices, then rerun `index_icpc_icd.py`.
- Low confidence: verify both indices are populated; check logs for warnings in each agent stage.

## Roadmap

- Web API (FastAPI) wrapper
- Caching for repeated queries
- Batch processing CLI and progress UI
- Evaluation metrics and calibration tools
- Optional web UI

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.

## Acknowledgments

- Sentence Transformers project for embedding models
- Elasticsearch for search infrastructure
- Ollama for local LLLM inference

---

Last updated: October 2025
LLM_TEMPERATURE = 0.2LLM_TEMPERATURE = 0.2
