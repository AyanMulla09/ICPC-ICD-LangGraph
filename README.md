# ICPC-2 to ICD-10 Intelligent Code Mapping System# ICPC-2 to ICD-10 Intelligent Code Mapping System



[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)

[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)



An intelligent multi-agent system that maps ICPC-2 (International Classification of Primary Care) codes to ICD-10 (International Classification of Diseases) codes using semantic search, LLM reasoning, and confidence scoring.An intelligent multi-agent system that maps ICPC-2 (International Classification of Primary Care) codes to ICD-10 (International Classification of Diseases) codes using semantic search, LLM reasoning, and confidence scoring.



## Table of Contents## Table of Contents



- Overview- Overview

- Features- Features

- Architecture- Architecture

- Requirements- Requirements

- Installation- Installation

- Configuration- Configuration

- Usage- Usage

- Example Output- Example Output

- Result Schema- Result Schema

- Project Structure- Project Structure

- Testing- Testing

- Troubleshooting- Troubleshooting

- Roadmap- Roadmap

- License- License

- Acknowledgments- Acknowledgments



## Overview## Overview



This project implements a six-agent orchestration pipeline that translates between two medical coding systems. Instead of simple keyword matching, each mapping is validated through semantic understanding, hybrid retrieval, and LLM-based reasoning to produce explainable, high-confidence results.This project implements a six-agent orchestration pipeline that translates between two medical coding systems. Instead of simple keyword matching, each mapping is validated through semantic understanding, hybrid retrieval, and LLM-based reasoning to produce explainable, high-confidence results.



Problem this solves: converting codes between ICPC-2 (common in primary care) and ICD-10 (widely used for billing, analytics, and hospital systems) is tedious and error-prone. This system automates the task and justifies its choices.Problem this solves: converting codes between ICPC-2 (common in primary care) and ICD-10 (widely used for billing, analytics, and hospital systems) is tedious and error-prone. This system automates the task and justifies its choices.



## Features## Features



- Multi-agent reasoning pipeline (analysis, search, validation, reflection, explanation, orchestration)- Multi-agent reasoning pipeline (analysis, search, validation, reflection, explanation, orchestration)

- Hybrid retrieval (semantic vectors + BM25 text search)- Hybrid retrieval (semantic vectors + BM25 text search)

- LLM-powered clinical interpretation and self-critique- LLM-powered clinical interpretation and self-critique

- Confidence scoring with classification-alignment bonus- Confidence scoring with classification-alignment bonus

- Ranked alternative ICD-10 candidates with scores- Ranked alternative ICD-10 candidates with scores

- Transparent reasoning trace for auditability- Transparent reasoning trace for auditability



## Architecture## Architecture



High-level flow:High-level flow:



``````

ICPC Code → SemanticAnalyzer → SearchAgent → ValidationAgent → ReflectionAgent → ExplanationAgent → ResultICPC Code → SemanticAnalyzer → SearchAgent → ValidationAgent → ReflectionAgent → ExplanationAgent → Result

                                 ▲                                                           │                                                                                            

                                 └──────────── OrchestratorAgent manages state ──────────────┘                                  OrchestratorAgent manages state 

``````



Key components:Key components:



- Embeddings: sentence-transformers/all-MiniLM-L6-v2 (384-dim) for fast, accurate semantic search- Embeddings: sentence-transformers/all-MiniLM-L6-v2 (384-dim) for fast, accurate semantic search

- Search: Elasticsearch 8.x with dense-vector and BM25 search- Search: Elasticsearch 8.x with dense-vector and BM25 search

- LLM: Ollama (e.g., llama3.1:8b) for clinical understanding and reflection- LLM: Ollama (e.g., llama3.1:8b) for clinical understanding and reflection

- Orchestration: simple, explicit agent pipeline (see `agents.py`)- Orchestration: simple, explicit agent pipeline (see `agents.py`)



## Requirements## Requirements



- Python 3.9+- Python 3.9+

- Elasticsearch 8.x reachable at the address configured in `config.py`- Elasticsearch 8.x reachable at the address configured in `config.py`

- Ollama running locally (or reachable at `OLLAMA_URL`)- Ollama running locally (or reachable at `OLLAMA_URL`)



## Installation## Installation



PowerShell (Windows) example:PowerShell (Windows) example:



```powershell```powershell

# Clone# Clone

git clone https://github.com/your-username/ICPC-ICD-LangGraph.gitgit clone https://github.com/your-username/ICPC-ICD-LangGraph.git

cd ICPC-ICD-LangGraphcd ICPC-ICD-LangGraph



# Create and activate venv# Create and activate venv

python -m venv .venvpython -m venv .venv

.\.venv\Scripts\Activate.ps1.\.venv\Scripts\Activate.ps1



# Install dependencies# Install dependencies

pip install -r requirements.txtpip install -r requirements.txt



# Ensure Elasticsearch is running (example using Docker)# Ensure Elasticsearch is running (example using Docker)

# (You may use your own ES deployment; version 8.11.x recommended)# (You may use your own ES deployment; version 8.11.x recommended)

docker run --name es8 -p 9200:9200 -e "discovery.type=single-node" -e "xpack.security.enabled=false" docker.elastic.co/elasticsearch/elasticsearch:8.11.0docker run --name es8 -p 9200:9200 -e "discovery.type=single-node" -e "xpack.security.enabled=false" docker.elastic.co/elasticsearch/elasticsearch:8.11.0



# Ensure Ollama is running and model available# Ensure Ollama is running and model available

ollama serveollama serve

ollama pull llama3.1:8bollama pull llama3.1:8b



# Index ICPC-2 and ICD-10 datasets into Elasticsearch (one-time)# Index ICPC-2 and ICD-10 datasets into Elasticsearch (one-time)

python index_icpc_icd.pypython index_icpc_icd.py



# Run the interactive mapper# Run the interactive mapper

python main.pypython main.py

``````



## Configuration## Configuration



Edit `config.py` to match your environment:Edit `config.py` to match your environment:



```python```python

ES_HOST = "localhost"ES_HOST = "localhost"

ES_PORT = 9200ES_PORT = 9200



OLLAMA_URL = "http://localhost:11434"OLLAMA_URL = "http://localhost:11434"

OLLAMA_MODEL = "llama3.1:8b"OLLAMA_MODEL = "llama3.1:8b"



EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"



LLM_TEMPERATURE = 0.2LLM_TEMPERATURE = 0.2

LLM_MAX_TOKENS = 1500LLM_MAX_TOKENS = 1500

LLM_TIMEOUT = 120LLM_TIMEOUT = 120

``````



## Usage## Usage



Programmatic example:Programmatic example:



```python```python

from main import ICPCtoICDSystemfrom main import ICPCtoICDSystem



system = ICPCtoICDSystem()system = ICPCtoICDSystem()

result = system.map_code("R05")  # ICPC-2: Coughresult = system.map_code("R05")  # ICPC-2: Cough



print(result["icd_code"], result["confidence"], result["explanation"])print(result["icd_code"], result["confidence"], result["explanation"])

``````



CLI example:CLI example:



```powershell```powershell

python main.pypython main.py

# When prompted, enter ICPC codes like: R05, D02, K01# When prompted, enter ICPC codes like: R05, D02, K01

``````



## Example Output## Example Output



``````

================================================================================================================================================================

Mapping Result for R05Mapping Result for R05

================================================================================================================================================================



Classifications:Classifications:

  ICPC (R05): Respiratory  ICPC (R05): Respiratory

  ICD-10 (R053): Symptoms  ICD-10 (R053): Symptoms



Primary Match: R053Primary Match: R053

  Description:  Chronic cough  Description:  Chronic cough

  Confidence:   70.49%  Confidence:   70.49%



Explanation: The ICPC-2 code R05 (Cough) maps to ICD-10 R053 (Chronic cough).Explanation: The ICPC-2 code R05 (Cough) maps to ICD-10 R053 (Chronic cough).

This mapping focuses on persistent cough presentation and clinical relevance.This mapping focuses on persistent cough presentation and clinical relevance.



Alternative Candidates:Alternative Candidates:

  1. R05.3: Chronic cough... (score: 0.88)  1. R05.3: Chronic cough... (score: 0.88)

  2. R059: Cough, unspecified... (score: 0.82)  2. R059: Cough, unspecified... (score: 0.82)

  3. R054: Cough syncope... (score: 0.78)  3. R054: Cough syncope... (score: 0.78)

  4. R10829: Epigastric tenderness... (score: 0.71)  4. R10829: Epigastric tenderness... (score: 0.71)

  5. R10816: Abdominal tenderness... (score: 0.68)  5. R10816: Abdominal tenderness... (score: 0.68)



================================================================================================================================================================

``````



## Result Schema## Result Schema



The `map_code` method returns a dictionary shaped like:The `map_code` method returns a dictionary shaped like:



```json```json

{{

  "icpc_code": "R05",  "icpc_code": "R05",

  "icd_code": "R05.3",  "icd_code": "R05.3",

  "icd_description": "Chronic cough",  "icd_description": "Chronic cough",

  "confidence": 0.7049,  "confidence": 0.7049,

  "explanation": "...",  "explanation": "...",

  "classification_info": {  "classification_info": {

    "icpc_code": "R05",    "icpc_code": "R05",

    "icpc_classification": "Respiratory",    "icpc_classification": "Respiratory",

    "icd_code": "R05.3",    "icd_code": "R05.3",

    "icd_classification": "Symptoms",    "icd_classification": "Symptoms",

    "classification_match": true    "classification_match": true

  },  },

  "candidates": [{ "code": "R05.3", "description": "Chronic cough", "score": 0.88 }],  "candidates": [{ "code": "R05.3", "description": "Chronic cough", "score": 0.88 }],

  "reasoning": ["Found 10 ICD-10 candidates", "Validation selected: R05.3", "Confidence score: 0.70"],  "reasoning": ["Found 10 ICD-10 candidates", "Validation selected: R05.3", "Confidence score: 0.70"],

  "errors": []  "errors": []

}}

``````



## Project Structure## Project Structure



``````

..

├── agents.py              # Agent implementations agents.py              # Agent implementations

├── config.py              # Configuration variables config.py              # Configuration variables

├── indexing.py            # ES index schemas and data loaders indexing.py            # ES index schemas and data loaders

├── index_icpc_icd.py      # Script to index ICPC-2 and ICD-10 index_icpc_icd.py      # Script to index ICPC-2 and ICD-10

├── main.py                # Entry point (interactive CLI + printing) main.py                # Entry point (interactive CLI + printing)

├── tools.py               # Search/LLM/validation tooling tools.py               # Search/LLM/validation tooling

├── tests/                 # Unit tests tests/                 # Unit tests

│   ├── test_confidence.py    test_confidence.py

│   ├── test_dataloader.py    test_dataloader.py

│   └── test_dedup.py    test_dedup.py

├── requirements.txt       # Python dependencies requirements.txt       # Python dependencies

└── README.md README.md

``````



## Testing## Testing



```powershell```powershell

python -m pytest tests -vpython -m pytest tests -v

``````



## Troubleshooting## Troubleshooting



- Elasticsearch connection issues: ensure ES is running and accessible at `ES_HOST:ES_PORT`.- Elasticsearch connection issues: ensure ES is running and accessible at `ES_HOST:ES_PORT`.

- Ollama model issues: run `ollama serve` and `ollama pull llama3.1:8b`.- Ollama model issues: run `ollama serve` and `ollama pull llama3.1:8b`.

- Embedding dimension mismatch: delete and recreate indices, then rerun `index_icpc_icd.py`.- Embedding dimension mismatch: delete and recreate indices, then rerun `index_icpc_icd.py`.

- Low confidence: verify both indices are populated; check logs for warnings in each agent stage.- Low confidence: verify both indices are populated; check logs for warnings in each agent stage.



## Roadmap## Roadmap



- Web API (FastAPI) wrapper- Web API (FastAPI) wrapper

- Caching for repeated queries- Caching for repeated queries

- Batch processing CLI and progress UI- Batch processing CLI and progress UI

- Evaluation metrics and calibration tools- Evaluation metrics and calibration tools

- Optional web UI- Optional web UI



## License## License



This project is licensed under the MIT License. See the `LICENSE` file for details.This project is licensed under the MIT License. See the `LICENSE` file for details.



## Acknowledgments## Acknowledgments



- Sentence Transformers project for embedding models- Sentence Transformers project for embedding models

- Elasticsearch for search infrastructure- Elasticsearch for search infrastructure

- Ollama for local LLM inference- Ollama for local LLM inference



------



Last updated: October 2025Last updated: October 2025


# ICPC-2 to ICD-10 Intelligent Code Mapping System

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

An intelligent multi-agent system that maps ICPC-2 (International Classification of Primary Care) codes to ICD-10 (International Classification of Diseases) codes using semantic search, LLM reasoning, and confidence scoring.

## Table of Contents

- Overview
- Features
- Architecture
- Requirements
- Installation
- Configuration
- Usage
- Example Output
- Result Schema
- Project Structure
- Testing
- Troubleshooting
- Roadmap
- License
- Acknowledgments

## Overview

This project implements a six-agent orchestration pipeline that translates between two medical coding systems. Instead of simple keyword matching, each mapping is validated through semantic understanding, hybrid retrieval, and LLM-based reasoning to produce explainable, high-confidence results.

Problem this solves: converting codes between ICPC-2 (common in primary care) and ICD-10 (widely used for billing, analytics, and hospital systems) is tedious and error-prone. This system automates the task and justifies its choices.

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
- Search: Elasticsearch 8.x with dense-vector and BM25 search
- LLM: Ollama (e.g., llama3.1:8b) for clinical understanding and reflection
- Orchestration: simple, explicit agent pipeline (see `agents.py`)

## Requirements

- Python 3.9+
- Elasticsearch 8.x reachable at the address configured in `config.py`
- Ollama running locally (or reachable at `OLLAMA_URL`)

## Installation

PowerShell (Windows) example:

```powershell
# Clone
git clone https://github.com/your-username/ICPC-ICD-LangGraph.git
cd ICPC-ICD-LangGraph

# Create and activate venv
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Ensure Elasticsearch is running (example using Docker)
# (You may use your own ES deployment; version 8.11.x recommended)
docker run --name es8 -p 9200:9200 -e "discovery.type=single-node" -e "xpack.security.enabled=false" docker.elastic.co/elasticsearch/elasticsearch:8.11.0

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
- Ollama for local LLM inference

---

Last updated: October 2025
# ICPC-2 to ICD-10 Intelligent Code Mapping System# ICPC-2 to ICD-10 Intelligent Code Mapping System# ICPC→ICD LangGraph Multi-Agent System



[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)

[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)A sophisticated AI agent system using LangGraph for intelligent ICPC-2 to ICD-10 code mapping with reasoning, reflection, and confidence scoring.

An intelligent multi-agent AI system for automated mapping between ICPC-2 (International Classification of Primary Care) and ICD-10 (International Classification of Diseases) medical codes using semantic search, LLM reasoning, and confidence scoring.

[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## Overview

## Architecture

This project implements a sophisticated **6-agent orchestration system** that intelligently translates between two major medical coding systems. Rather than simple rule-based matching, each mapping is validated through semantic understanding, hybrid search, and LLM-powered reasoning to provide high-confidence clinical code mappings.

An intelligent multi-agent AI system for automated mapping between ICPC-2 (International Classification of Primary Care) and ICD-10 (International Classification of Diseases) medical codes using semantic search, LLM reasoning, and confidence scoring.

**Key Problem Solved**: Medical professionals often need to convert patient records between ICPC-2 (used in primary care) and ICD-10 (used in hospital/insurance systems), but manual mapping is time-consuming and error-prone. This system automates the process with explainable AI reasoning.

### 6-Agent Pipeline

## Architecture

## 🎯 Overview

### Multi-Agent Pipeline

```

The system orchestrates 6 specialized agents that work together to produce high-quality mappings:

This project implements a sophisticated **6-agent orchestration system** that intelligently translates between two major medical coding systems. Rather than simple rule-based matching, each mapping is validated through semantic understanding, hybrid search, and LLM-powered reasoning to provide high-confidence clinical code mappings.SemanticAnalyzer → SearchAgent → ValidationAgent → ReflectionAgent → ExplanationAgent

```

                                                                            ↓

                   OrchestratorAgent                         

              (Coordinates pipeline)                         **Key Problem Solved**: Medical professionals often need to convert patient records between ICPC-2 (used in primary care) and ICD-10 (used in hospital/insurance systems), but manual mapping is time-consuming and error-prone. This system automates the process with explainable AI reasoning.                                 OrchestratorAgent (coordinates all)



  ```

  → [1] SemanticAnalyzer

          Extracts clinical meaning of ICPC code (LLM)## 🏗 Architecture

  

  → [2] SearchAgent**Agent Responsibilities:**

          Performs hybrid semantic + BM25 search (384-dim embeddings)

          Returns top-10 ICD-10 candidates### Multi-Agent Pipeline

  

  → [3] ValidationAgent1. **SemanticAnalyzer** - Understands the clinical meaning of ICPC codes using LLM

          Scores semantic compatibility of candidates

          Selects best-fit ICD-10 codeThe system orchestrates 6 specialized agents that work together to produce high-quality mappings:2. **SearchAgent** - Performs hybrid semantic + keyword search for ICD-10 candidates

  

  → [4] ReflectionAgent3. **ValidationAgent** - Validates candidate quality using semantic compatibility

          Self-critique: "Does this mapping make clinical sense?"

          LLM validation of mapping quality```4. **ReflectionAgent** - Self-critique: "Does this ICD code really match?"

  

  → [5] ExplanationAgent5. **ExplanationAgent** - Generates human-readable explanation & confidence score

           Generates human-readable explanation

           Calculates final confidence score                   OrchestratorAgent                         6. **OrchestratorAgent** - Coordinates the full pipeline

```

              (Coordinates pipeline)                         

### Key Components

### Key Features

| Component | Technology | Purpose |

|-----------|-----------|---------|  

| **Embedding Model** | sentence-transformers/all-MiniLM-L6-v2 | 384-dim semantic vectors for fast search |

| **Search Engine** | Elasticsearch 8.11.0 | Hybrid semantic + BM25 retrieval |  → [1] SemanticAnalyzer-  Multi-agent reasoning system with LangGraph

| **LLM Reasoning** | Ollama (llama3.1:8b) | Clinical understanding & validation |

| **Orchestration** | LangGraph | Agent coordination & state management |          Extracts clinical meaning of ICPC code (LLM)-  Hybrid semantic + BM25 search



## Features  -  LLM-powered code understanding (Ollama)



- Multi-Agent Reasoning - Orchestrated pipeline with 6 specialized agents  → [2] SearchAgent-  Validation with semantic compatibility scoring

- Hybrid Search - Combines semantic (vector) + lexical (BM25) search

- LLM-Powered Understanding - Clinical code meaning extraction via LLM          Performs hybrid semantic + BM25 search (384-dim embeddings)-  Agent reflection and self-critique

- Semantic Validation - Validates mapping quality through embeddings

- Self-Critique - Reflection agent validates mapping logic          Returns top-10 ICD-10 candidates-  Confidence scoring (0-1 scale)

- Confidence Scoring - Explainable 0-100% confidence metric

- Reasoning Trace - Full audit trail of mapping decisions  -  Detailed reasoning trace for interpretability

- Alternative Candidates - Top-5 alternative ICD-10 codes with scores

- Classification Matching - Validates ICPC/ICD-10 category alignment  → [3] ValidationAgent-  384-dim embeddings (all-MiniLM) for speed



## Quick Start          Scores semantic compatibility of candidates



### Prerequisites          Selects best-fit ICD-10 code## Setup



- **Python 3.9+**  

- **Docker** (for Elasticsearch)

- **Ollama** (for local LLM)  → [4] ReflectionAgent### Prerequisites

- **4GB+ RAM** (recommended)

          Self-critique: "Does this mapping make clinical sense?"

### Installation

          LLM validation of mapping quality- Docker (for Elasticsearch + Kibana)

```bash

# 1. Clone repository  - Ollama with llama3.1:8b model

git clone https://github.com/yourusername/icpc-icd-mapping.git

cd icpc-icd-mapping  → [5] ExplanationAgent- Python 3.9+



# 2. Create Python environment           Generates human-readable explanation

python -m venv venv

source venv/bin/activate  # On Windows: venv\Scripts\activate           Calculates final confidence score### Installation



# 3. Install dependencies```

pip install -r requirements.txt

```bash

# 4. Start Elasticsearch (in separate terminal)

docker compose -f docker-compose.yml up -d### Key Components# Navigate to project



# 5. Start Ollama (in separate terminal)cd "C:\Project 2\ICPC-ICD-LangGraph"

ollama serve

ollama pull llama3.1:8b| Component | Technology | Purpose |



# 6. Index medical codes (one-time setup)|-----------|-----------|---------|# Install dependencies

python index_icpc_icd.py

| **Embedding Model** | sentence-transformers/all-MiniLM-L6-v2 | 384-dim semantic vectors for fast search |pip install -r requirements.txt

# 7. Run the system

python main.py| **Search Engine** | Elasticsearch 8.11.0 | Hybrid semantic + BM25 retrieval |

```

| **LLM Reasoning** | Ollama (llama3.1:8b) | Clinical understanding & validation |# Ensure services are running

## Usage

| **Orchestration** | LangGraph | Agent coordination & state management |# Terminal 1: Elasticsearch + Kibana

### Basic Mapping

docker compose -f ../Build/docker-compose.yml up -d

```python

from main import ICPCtoICDSystem##  Features



# Initialize system# Terminal 2: Ollama

system = ICPCtoICDSystem()

-  **Multi-Agent Reasoning** - Orchestrated pipeline with 6 specialized agentsollama serve

# Map ICPC code to ICD-10

result = system.map_code("R05")  # Cough-  **Hybrid Search** - Combines semantic (vector) + lexical (BM25) search



print(f"ICPC Code: {result['icpc_code']}")-  **LLM-Powered Understanding** - Clinical code meaning extraction via LLM# Terminal 3: Index data (if not already done)

print(f"ICD-10 Code: {result['icd_code']}")

print(f"Confidence: {result['confidence']:.1%}")-  **Semantic Validation** - Validates mapping quality through embeddingspython index_icpc_icd.py

print(f"Explanation: {result['explanation']}")

```-  **Self-Critique** - Reflection agent validates mapping logic



### Output Example-  **Confidence Scoring** - Explainable 0-100% confidence metric# Terminal 4: Run the system



```-  **Reasoning Trace** - Full audit trail of mapping decisionspython main.py

================================================================================

Mapping Result for R05-  **Alternative Candidates** - Top-5 alternative ICD-10 codes with scores```

================================================================================

-  **Classification Matching** - Validates ICPC/ICD-10 category alignment

Classifications:

  ICPC (R05): Respiratory## Usage

  ICD-10 (R053): Symptoms

## 🚀 Quick Start

Primary Match: R053

   Description:  Chronic cough### Run Mapping

   Confidence:   70.49%

### Prerequisites

Explanation: The ICPC-2 code R05, "Cough", maps to the ICD-10 code R053, 

"Chronic cough". This mapping is accurate because both codes refer to a persistent ```python

cough lasting beyond typical acute duration...

- **Python 3.9+**from main import ICPCtoICDSystem

Alternative Candidates:

  1. R05.3: Chronic cough... (score: 0.88)- **Docker** (for Elasticsearch)

  2. R059: Cough, unspecified... (score: 0.82)

  3. R054: Cough syncope... (score: 0.78)- **Ollama** (for local LLM)system = ICPCtoICDSystem()

  4. R10829: Epigastric tenderness... (score: 0.71)

  5. R10816: Abdominal tenderness... (score: 0.68)- **4GB+ RAM** (recommended)



================================================================================# Map single code

```

### Installationresult = system.map_code("R05")  # Cough

### Batch Processing



```python

# Map multiple codes```bashprint(f"ICD-10: {result['icd_code']}")

codes = ["R05", "D02", "A01", "P02", "L01"]

results = [system.map_code(code) for code in codes]# 1. Clone repositoryprint(f"Confidence: {result['confidence']:.1%}")



# Access resultsgit clone https://github.com/yourusername/icpc-icd-mapping.gitprint(f"Explanation: {result['explanation']}")

for result in results:

    print(f"{result['icpc_code']} → {result['icd_code']} ({result['confidence']:.0%})")cd icpc-icd-mapping```

```



## Result Structure

# 2. Create Python environment### Batch Mapping

```json

{python -m venv venv

  "icpc_code": "R05",

  "icd_code": "R05.3",source venv/bin/activate  # On Windows: venv\Scripts\activate```python

  "icd_description": "Chronic cough",

  "confidence": 0.7049,codes = ["R05", "D02", "A01", "P02", "L01"]

  "explanation": "Detailed clinical explanation...",

  "classification_info": {# 3. Install dependenciesresults = []

    "icpc_classification": "Respiratory",

    "icd_classification": "Symptoms",pip install -r requirements.txt

    "classification_match": true

  },for code in codes:

  "candidates": [

    {# 4. Start Elasticsearch (in separate terminal)    result = system.map_code(code)

      "code": "R05.3",

      "description": "Chronic cough",docker compose -f docker-compose.yml up -d    results.append(result)

      "score": 0.88

    },```

    ...

  ],# 5. Start Ollama (in separate terminal)

  "reasoning": [

    "Clinical meaning: R05 represents cough as a respiratory symptom...",ollama serve## Result Structure

    "Found 10 ICD-10 candidates",

    "Validation selected: R05.3",ollama pull llama3.1:8b

    "Reflection: YES - ICD-10 captures same clinical concept",

    "Confidence score: 70.49%"```json

  ],

  "errors": []# 6. Index medical codes (one-time setup){

}

```python index_icpc_icd.py  "icpc_code": "R05",



## Confidence Scoring  "icd_code": "R05.9",



Confidence is calculated as a weighted combination of three factors:# 7. Run the system  "icd_description": "Cough, unspecified",



**Confidence = 0.35 × Semantic Score + 0.35 × Validation Score + 0.30 × LLM Score**python main.py  "confidence": 0.87,



| Factor | Source | Range | Description |```  "explanation": "ICD-10 code R05.9 captures the core symptom of cough...",

|--------|--------|-------|-------------|

| **Semantic Score** | Hybrid search | 0.0-1.0 | Vector similarity + BM25 ranking |  "candidates": [

| **Validation Score** | Embedding compatibility | 0.0-1.0 | Cosine similarity of code descriptions |

| **LLM Score** | Reflection agent | 0.0-1.0 | LLM judgment of mapping correctness |## 📖 Usage    {



**Confidence Boost**: +15% if ICPC and ICD-10 categories match (e.g., both "Respiratory")      "code": "R05.9",



## Configuration### Basic Mapping      "description": "Cough, unspecified",



Edit `config.py` to customize:      "score": 0.95



```python```python    },

# Embedding configuration

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"from main import ICPCtoICDSystem    ...

EMBEDDING_DIM = 384

  ],

# Elasticsearch

ES_HOST = "localhost"# Initialize system  "reasoning": [

ES_PORT = 9200

system = ICPCtoICDSystem()    "Semantic meaning: ICPC R05 represents cough as a symptom...",

# LLM (Ollama)

OLLAMA_URL = "http://localhost:11434"    "Found 10 ICD-10 candidates",

OLLAMA_MODEL = "llama3.1:8b"

LLM_TEMPERATURE = 0.2  # Lower = more deterministic# Map ICPC code to ICD-10    "Validation selected: R05.9",

LLM_MAX_TOKENS = 1500

LLM_TIMEOUT = 120result = system.map_code("R05")  # Cough    "Reflection: YES - ICD-10 captures same clinical concept",

```

    "Confidence score: 0.87"

## Project Structure

print(f"ICPC Code: {result['icpc_code']}")  ],

```

.print(f"ICD-10 Code: {result['icd_code']}")  "errors": []

 main.py                 # Entry point & result formatting

 agents.py              # 6 agent implementationsprint(f"Confidence: {result['confidence']:.1%}")}

 tools.py               # Search, LLM, validation tools

 indexing.py            # Elasticsearch indexingprint(f"Explanation: {result['explanation']}")```

 index_icpc_icd.py      # Data indexing script

 config.py              # Configuration```

 requirements.txt       # Python dependencies

 tests/                 # Unit tests## Confidence Score Breakdown

    test_confidence.py

    test_dataloader.py### Output Example

    test_dedup.py

 README.mdConfidence = 0.35 × Semantic Score + 0.35 × Validation Score + 0.30 × LLM Score

```

```

## Testing

================================================================================- **Semantic Score**: From hybrid search (0-1)

```bash

# Run full system test with interactive inputMapping Result for R05- **Validation Score**: From semantic compatibility test (0-1)

python main.py

================================================================================- **LLM Score**: From reflection agent validation (0-1)

# Run unit tests

python -m pytest tests/ -v



# Test specific module📋 Classifications:## Configuration

python -m pytest tests/test_confidence.py -v

```  ICPC (R05): Respiratory



## Performance  ICD-10 (R053): SymptomsEdit `config.py` to customize:



Typical performance on a modern machine (4-core CPU, 8GB RAM):



| Task | Time | Notes |🎯 Primary Match: R053- `EMBEDDING_MODEL`: Embedding model (default: all-MiniLM-L6-v2)

|------|------|-------|

| Single mapping | 2-5 sec | 1 ICPC → 1 ICD-10 |   Description:  Chronic cough- `EMBEDDING_DIM`: Embedding dimension (default: 384)

| Batch (10 codes) | 25-50 sec | Parallel possible |

| Search latency | <200ms | Elasticsearch query |   Confidence:   70.49%- `OLLAMA_MODEL`: LLM model (default: llama3.1:8b)

| LLM reasoning | 1-3 sec | Per agent call |

- `CONFIDENCE_THRESHOLD_*`: Confidence thresholds for different levels

## Troubleshooting

📝 Explanation: The ICPC-2 code R05, "Cough", maps to the ICD-10 code R053, - `REFLECTION_DEPTH`: Number of reflection iterations

### Issue: "Elasticsearch connection refused"

```bash"Chronic cough". This mapping is accurate because both codes refer to a persistent 

# Start Elasticsearch

docker compose -f docker-compose.yml up -dcough lasting beyond typical acute duration...## Testing



# Verify it's running

curl http://localhost:9200

```🔄 Alternative Candidates:```bash



### Issue: "Ollama not found"  1. R05.3: Chronic cough... (score: 0.88)# Run full pipeline test

```bash

# Start Ollama service  2. R059: Cough, unspecified... (score: 0.82)python main.py

ollama serve

  3. R054: Cough syncope... (score: 0.78)

# In another terminal, pull model

ollama pull llama3.1:8b  4. R10829: Epigastric tenderness... (score: 0.71)# Interactive CLI (coming soon)

```

  5. R10816: Abdominal tenderness... (score: 0.68)python cli.py

### Issue: "Embedding dimension mismatch"

```bash

# Delete old indices and re-index

curl -X DELETE http://localhost:9200/icpc-2================================================================================# Run test suite

curl -X DELETE http://localhost:9200/icd-10

python index_icpc_icd.py```python test_agents.py

```

```

### Issue: Low confidence scores

- Verify Elasticsearch has indexed data: `curl http://localhost:9200/icpc-2/_count`### Batch Processing

- Check Ollama model is running: `curl http://localhost:11434/api/tags`

- Increase `LLM_TEMPERATURE` in config.py for more exploratory reasoning## Performance



## Classification Mapping Reference```python



The system validates that ICPC and ICD-10 codes belong to compatible categories:# Map multiple codesOn a typical machine:



| ICPC Letter | Category | Maps to ICD-10 Range |codes = ["R05", "D02", "A01", "P02", "L01"]- Single mapping: 2-5 seconds

|-------------|----------|-------------------|

| A | General | A00-B99, Z00-Z99 |results = [system.map_code(code) for code in codes]- Batch (10 codes): 30-60 seconds

| B | Blood | D50-D89 |

| D | Digestive | K00-K95 |- Search latency: <200ms

| R | Respiratory | J00-J99 |

| K | Circulatory | I00-I99 |# Access results- LLM call: 1-3 seconds per agent

| L | Musculoskeletal | M00-M99 |

| N | Neurological | G00-G99 |for result in results:

| P | Psychological | F01-F99 |

    print(f"{result['icpc_code']} → {result['icd_code']} ({result['confidence']:.0%})")## Troubleshooting

## Data Sources

```

- **ICPC-2**: International Classification of Primary Care (Version 2)

- **ICD-10**: International Classification of Diseases (FY 2025)**Issue: "Elasticsearch not found"**



## Contributing## 📊 Result Structure```bash



Contributions welcome! Areas for improvement:docker compose -f ../Build/docker-compose.yml up -d



- [ ] Add more comprehensive mapping rules```json```

- [ ] Implement caching layer for repeated codes

- [ ] Create web API with FastAPI/Flask{

- [ ] Build interactive CLI dashboard

- [ ] Add batch processing with progress tracking  "icpc_code": "R05",**Issue: "Ollama connection refused"**

- [ ] Implement mapping accuracy evaluation metrics

- [ ] Create visualization dashboard for mappings  "icd_code": "R05.3",```bash



## Roadmap  "icd_description": "Chronic cough",ollama serve



- **v1.1** - Web API endpoint (FastAPI)  "confidence": 0.7049,```

- **v1.2** - Caching layer & batch processing

- **v1.3** - Interactive CLI with history  "explanation": "Detailed clinical explanation...",

- **v2.0** - Fine-tuned medical LLM

- **v2.1** - Mapping confidence calibration  "classification_info": {**Issue: Dimension mismatch**



## License    "icpc_classification": "Respiratory",- Ensure indices were created with all-MiniLM (384-dim)



MIT License - see LICENSE file for details    "icd_classification": "Symptoms",- Delete old indices: `curl -X DELETE http://localhost:9200/icpc-2`



## Author    "classification_match": true



Created as an intelligent medical code mapping solution.  },## Next Steps



## Acknowledgments  "candidates": [



- Ollama for local LLM inference    {- [ ] Add persistent result storage

- Sentence Transformers community

- Elasticsearch team      "code": "R05.3",- [ ] Implement batch processing pipeline

- Medical code classification standards committees

      "description": "Chronic cough",- [ ] Create web API with FastAPI

---

      "score": 0.88- [ ] Add interactive CLI

**Last Updated**: October 2025

**Status**: Active Development    },- [ ] Implement caching for repeated codes


    ...- [ ] Add accuracy evaluation metrics

  ],- [ ] Create visualization dashboard

  "reasoning": [

    "Clinical meaning: R05 represents cough as a respiratory symptom...",## Architecture Diagram

    "Found 10 ICD-10 candidates",

    "Validation selected: R05.3",```

    "Reflection: YES - ICD-10 captures same clinical concept",User Input (ICPC Code)

    "Confidence score: 70.49%"    ↓

  ],[OrchestratorAgent]

  "errors": []    → [SemanticAnalyzer]

}       → Get code details (ES)

```       → LLM: Understand meaning

    

## 🎓 Confidence Scoring    → [SearchAgent]

       → Build search query

Confidence is calculated as a weighted combination of three factors:       → Hybrid search (ES)

    

**Confidence = 0.35 × Semantic Score + 0.35 × Validation Score + 0.30 × LLM Score**    → [ValidationAgent]

       → Score candidates

| Factor | Source | Range | Description |       → Select best match

|--------|--------|-------|-------------|    

| **Semantic Score** | Hybrid search | 0.0-1.0 | Vector similarity + BM25 ranking |    → [ReflectionAgent]

| **Validation Score** | Embedding compatibility | 0.0-1.0 | Cosine similarity of code descriptions |       → LLM: Validate mapping

| **LLM Score** | Reflection agent | 0.0-1.0 | LLM judgment of mapping correctness |    

    → [ExplanationAgent]

**Confidence Boost**: +15% if ICPC and ICD-10 categories match (e.g., both "Respiratory")        → LLM: Generate explanation

        → Calculate confidence

##  Configuration    

    ↓

Edit `config.py` to customize:Result with Confidence & Explanation

```

```python

# Embedding configuration## References

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

EMBEDDING_DIM = 384- LangGraph: https://github.com/langchain-ai/langgraph

- Elasticsearch: https://www.elastic.co/

# Elasticsearch- Ollama: https://ollama.ai/

ES_HOST = "localhost"- Sentence Transformers: https://www.sbert.net/

ES_PORT = 9200

---

# LLM (Ollama)

OLLAMA_URL = "http://localhost:11434"**Status**: 🟢 Ready for Week 3 Testing & Evaluation

OLLAMA_MODEL = "llama3.1:8b"

LLM_TEMPERATURE = 0.2  # Lower = more deterministicCreated as part of ICPC→ICD Mapping project (Week 2-3 implementation)

LLM_MAX_TOKENS = 1500
LLM_TIMEOUT = 120
```

## 📁 Project Structure

```
.
 main.py                 # Entry point & result formatting
 agents.py              # 6 agent implementations
 tools.py               # Search, LLM, validation tools
 indexing.py            # Elasticsearch indexing
 index_icpc_icd.py      # Data indexing script
 config.py              # Configuration
 requirements.txt       # Python dependencies
 tests/                 # Unit tests
    test_confidence.py
    test_dataloader.py
    test_dedup.py
 README.md
```

## 🧪 Testing

```bash
# Run full system test with interactive input
python main.py

# Run unit tests
python -m pytest tests/ -v

# Test specific module
python -m pytest tests/test_confidence.py -v
```

## 📈 Performance

Typical performance on a modern machine (4-core CPU, 8GB RAM):

| Task | Time | Notes |
|------|------|-------|
| Single mapping | 2-5 sec | 1 ICPC → 1 ICD-10 |
| Batch (10 codes) | 25-50 sec | Parallel possible |
| Search latency | <200ms | Elasticsearch query |
| LLM reasoning | 1-3 sec | Per agent call |

## 🔧 Troubleshooting

### Issue: "Elasticsearch connection refused"
```bash
# Start Elasticsearch
docker compose -f docker-compose.yml up -d

# Verify it's running
curl http://localhost:9200
```

### Issue: "Ollama not found"
```bash
# Start Ollama service
ollama serve

# In another terminal, pull model
ollama pull llama3.1:8b
```

### Issue: "Embedding dimension mismatch"
```bash
# Delete old indices and re-index
curl -X DELETE http://localhost:9200/icpc-2
curl -X DELETE http://localhost:9200/icd-10
python index_icpc_icd.py
```

### Issue: Low confidence scores
- Verify Elasticsearch has indexed data: `curl http://localhost:9200/icpc-2/_count`
- Check Ollama model is running: `curl http://localhost:11434/api/tags`
- Increase `LLM_TEMPERATURE` in config.py for more exploratory reasoning

## 🔄 Classification Mapping Reference

The system validates that ICPC and ICD-10 codes belong to compatible categories:

| ICPC Letter | Category | Maps to ICD-10 Range |
|-------------|----------|-------------------|
| A | General | A00-B99, Z00-Z99 |
| B | Blood | D50-D89 |
| D | Digestive | K00-K95 |
| R | Respiratory | J00-J99 |
| K | Circulatory | I00-I99 |
| L | Musculoskeletal | M00-M99 |
| N | Neurological | G00-G99 |
| P | Psychological | F01-F99 |

## 📚 Data Sources

- **ICPC-2**: International Classification of Primary Care (Version 2)
- **ICD-10**: International Classification of Diseases (FY 2025)

## 🤝 Contributing

Contributions welcome! Areas for improvement:

- [ ] Add more comprehensive mapping rules
- [ ] Implement caching layer for repeated codes
- [ ] Create web API with FastAPI/Flask
- [ ] Build interactive CLI dashboard
- [ ] Add batch processing with progress tracking
- [ ] Implement mapping accuracy evaluation metrics
- [ ] Create visualization dashboard for mappings

## 📋 Roadmap

- **v1.1** - Web API endpoint (FastAPI)
- **v1.2** - Caching layer & batch processing
- **v1.3** - Interactive CLI with history
- **v2.0** - Fine-tuned medical LLM
- **v2.1** - Mapping confidence calibration

## 📄 License

MIT License - see LICENSE file for details

## 👨💼 Author

Created as an intelligent medical code mapping solution.

## 🙏 Acknowledgments

- Ollama for local LLM inference
- Sentence Transformers community
- Elasticsearch team
- Medical code classification standards committees

---

**Last Updated**: October 2025  
**Status**: Active Development 🟢
