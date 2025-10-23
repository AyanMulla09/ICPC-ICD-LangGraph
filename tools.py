"""Shared tools"""
import logging
from typing import List, Dict, Optional
from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer
import requests

logger = logging.getLogger(__name__)

ICPC_CLASSIFICATIONS = {
    "A": "General and Unspecified", "B": "Blood",
    "D": "Digestive", "F": "Eye", "H": "Ear",
    "K": "Circulatory", "L": "Musculoskeletal",
    "N": "Neurological", "P": "Psychological",
    "R": "Respiratory", "S": "Skin",
    "T": "Endocrine", "U": "Urological",
    "W": "Pregnancy", "X": "Female Genital",
    "Y": "Male Genital", "Z": "Social"
}

ICD10_CLASSIFICATIONS = {
    "A00-B99": "Infectious", "C00-D49": "Neoplasms",
    "D50-D89": "Blood", "E00-E89": "Endocrine",
    "F01-F99": "Mental", "G00-G99": "Nervous",
    "H00-H59": "Eye", "H60-H95": "Ear",
    "I00-I99": "Circulatory", "J00-J99": "Respiratory",
    "K00-K95": "Digestive", "L00-L99": "Skin",
    "M00-M99": "Musculoskeletal", "N00-N99": "Genitourinary",
    "O00-O9A": "Pregnancy", "P00-P96": "Perinatal",
    "Q00-Q99": "Congenital", "R00-R99": "Symptoms",
    "S00-T88": "Injury", "V00-Y99": "External",
    "Z00-Z99": "Health", "U00-U85": "Special"
}

CLASSIFICATION_MAPPING = {
    "B": ["D50-D89"], "D": ["K00-K95"],
    "F": ["H00-H59"], "H": ["H60-H95"],
    "K": ["I00-I99"], "L": ["M00-M99"],
    "N": ["G00-G99"], "P": ["F01-F99"],
    "R": ["J00-J99"], "S": ["L00-L99"],
    "T": ["E00-E89"], "U": ["N00-N99"],
    "W": ["O00-O9A"], "X": ["L00-L99", "N00-N99"],
    "Y": ["N00-N99"], "Z": ["Z00-Z99"],
}

class ClassificationMatcher:
    @staticmethod
    def get_icpc_classification(icpc_code: str) -> Optional[str]:
        if not icpc_code or len(icpc_code) < 1:
            return None
        letter = icpc_code[0].upper()
        return ICPC_CLASSIFICATIONS.get(letter)
    
    @staticmethod
    def get_icd10_classification(icd_code: str) -> Optional[str]:
        if not icd_code or len(icd_code) < 1:
            return None
        icd_code = icd_code.upper()
        for range_key, classification in ICD10_CLASSIFICATIONS.items():
            if "-" in range_key:
                start, end = range_key.split("-")
                if start <= icd_code <= end:
                    return classification
        return None
    
    @staticmethod
    def classifications_match(icpc_code: str, icd_code: str) -> bool:
        icpc_letter = icpc_code[0].upper() if icpc_code else None
        if not icpc_letter or icpc_letter not in CLASSIFICATION_MAPPING:
            return False
        expected_ranges = CLASSIFICATION_MAPPING.get(icpc_letter, [])
        icd_code = icd_code.upper()
        for range_key in expected_ranges:
            if "-" in range_key:
                start, end = range_key.split("-")
                if start <= icd_code <= end:
                    return True
        return False

class SearchTool:
    def __init__(self, es_client: Elasticsearch, embedding_model: SentenceTransformer):
        self.es = es_client
        self.model = embedding_model
        self.classifier = ClassificationMatcher()
    
    def get_code_details(self, code: str, index: str) -> Optional[Dict]:
        try:
            query = {"query": {"term": {"code": code.upper()}}}
            result = self.es.search(index=index, query=query["query"])
            if result["hits"]["total"]["value"] > 0:
                return result["hits"]["hits"][0]["_source"]
            return None
        except Exception as e:
            logger.error(f"Error: {e}")
            return None
    
    def semantic_search(self, query_text: str, index: str, top_k: int = 10) -> List[Dict]:
        try:
            query_embedding = self.model.encode(query_text, convert_to_numpy=True).tolist()
            knn_query = {
                "field": "embedding",
                "query_vector": query_embedding,
                "k": top_k,
                "num_candidates": top_k * 5
            }
            results = self.es.search(index=index, knn=knn_query, size=top_k)
            matches = []
            for hit in results["hits"]["hits"]:
                match = hit["_source"].copy()
                match["_score"] = hit["_score"]
                matches.append(match)
            return matches
        except Exception as e:
            logger.error(f"Semantic search error: {e}")
            return []
    
    def bm25_search(self, query_text: str, index: str, top_k: int = 10, fields: Optional[List[str]] = None) -> List[Dict]:
        try:
            search_fields = fields or ["full_text"]
            query_body = {"multi_match": {"query": query_text, "fields": search_fields, "fuzziness": "AUTO"}}
            results = self.es.search(index=index, query=query_body, size=top_k)
            matches = []
            for hit in results["hits"]["hits"]:
                match = hit["_source"].copy()
                match["_score"] = hit["_score"]
                matches.append(match)
            return matches
        except Exception as e:
            logger.error(f"BM25 error: {e}")
            return []
    
    def hybrid_search(self, query_text: str, index: str, top_k: int = 10, semantic_weight: float = 0.6, bm25_weight: float = 0.4) -> List[Dict]:
        semantic_results = self.semantic_search(query_text, index, top_k)
        bm25_results = self.bm25_search(query_text, index, top_k)
        combined = {}
        for result in semantic_results:
            code = result["code"]
            combined[code] = {**result, "semantic_score": result.get("_score", 0), "bm25_score": 0, "combined_score": result.get("_score", 0) * semantic_weight}
        for result in bm25_results:
            code = result["code"]
            if code in combined:
                combined[code]["bm25_score"] = result.get("_score", 0)
                combined[code]["combined_score"] = combined[code]["semantic_score"] * semantic_weight + result.get("_score", 0) * bm25_weight
            else:
                combined[code] = {**result, "semantic_score": 0, "bm25_score": result.get("_score", 0), "combined_score": result.get("_score", 0) * bm25_weight}
        ranked = sorted(combined.values(), key=lambda x: x["combined_score"], reverse=True)
        
        # Filter results: for ICD-10 index, exclude pure ICPC format codes (letter + 2 digits with no dots/decimals)
        if index.lower() == "icd-10":
            filtered = []
            for item in ranked:
                code = item.get("code", "").upper()
                # Exclude codes that look like pure ICPC format (single letter + 1-2 digits, no dots)
                if not (len(code) <= 3 and len(code) >= 2 and code[0].isalpha() and code[1:].isdigit()):
                    filtered.append(item)
            ranked = filtered
        
        return ranked[:top_k]

class LLMTool:
    def __init__(self, ollama_url: str, model: str, temperature: float = 0.2, max_tokens: int = 1500, timeout: int = 120):
        self.ollama_url = ollama_url
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.api_url = f"{ollama_url}/api/generate"
    
    def call(self, prompt: str, temperature: Optional[float] = None, max_tokens: Optional[int] = None) -> Optional[str]:
        try:
            temp = temperature or self.temperature
            tokens = max_tokens or self.max_tokens
            system_context = "You are an expert medical coder specializing in ICPC-2 and ICD-10."
            full_prompt = f"{system_context}\n\n{prompt}"
            payload = {"model": self.model, "prompt": full_prompt, "temperature": temp, "num_predict": tokens, "stream": False}
            response = requests.post(self.api_url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            result = response.json()
            text = result.get("response", "").strip()
            return text
        except Exception as e:
            logger.error(f"LLM error: {e}")
            return None

class ValidationTool:
    def __init__(self):
        self.classifier = ClassificationMatcher()
    
    def semantic_compatibility(self, icpc_text: str, icd_text: str, embedding_model: SentenceTransformer) -> float:
        try:
            icpc_emb = embedding_model.encode(icpc_text)
            icd_emb = embedding_model.encode(icd_text)
            dot_product = (icpc_emb * icd_emb).sum()
            norm_icpc = (icpc_emb * icpc_emb).sum() ** 0.5
            norm_icd = (icd_emb * icd_emb).sum() ** 0.5
            similarity = dot_product / (norm_icpc * norm_icd + 1e-8)
            return float(similarity)
        except Exception as e:
            logger.error(f"Validation error: {e}")
            return 0.0
    
    def calculate_confidence(self, semantic_score: float, validation_score: float, llm_confidence: float, icpc_code: Optional[str] = None, icd_code: Optional[str] = None) -> float:
        confidence = semantic_score * 0.35 + validation_score * 0.35 + llm_confidence * 0.30
        if icpc_code and icd_code and self.classifier.classifications_match(icpc_code, icd_code):
            confidence *= 1.15
            logger.info(f"Classification match bonus: {icpc_code} -> {icd_code}")
        return min(1.0, max(0.0, confidence))
    
    def get_classification_info(self, icpc_code: str, icd_code: str) -> Dict:
        return {
            "icpc_code": icpc_code,
            "icpc_classification": self.classifier.get_icpc_classification(icpc_code) or "Unknown",
            "icd_code": icd_code,
            "icd_classification": self.classifier.get_icd10_classification(icd_code) or "Unknown",
            "classification_match": self.classifier.classifications_match(icpc_code, icd_code)
        }
