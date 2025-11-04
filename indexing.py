"""
Indexing module for ICPC-2 and ICD-10 codes
Reusable from existing Build folder
"""

import logging
from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk
from sentence_transformers import SentenceTransformer
import pandas as pd
from typing import List, Dict
import numpy as np
from tqdm import tqdm

logger = logging.getLogger(__name__)


class EmbeddingModel:
    """Wrapper for embedding models"""
    
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """Initialize embedding model"""
        logger.info(f"Loading embedding model: {model_name}")
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        logger.info(f"Embedding dimension: {self.dimension}")
    
    def embed(self, texts: List[str], batch_size: int = 128) -> np.ndarray:
        """Generate embeddings with batching"""
        all_embeddings = []
        
        with tqdm(total=len(texts), desc="Embedding", unit="text", ncols=100) as pbar:
            for i in range(0, len(texts), batch_size):
                batch_texts = texts[i:i+batch_size]
                embeddings = self.model.encode(batch_texts, convert_to_numpy=True, 
                                              show_progress_bar=False)
                all_embeddings.append(embeddings)
                pbar.update(len(batch_texts))
        
        return np.vstack(all_embeddings)


class ElasticsearchManager:
    """Manages Elasticsearch connection and indexing"""
    
    def __init__(self, host: str = "localhost", port: int = 9200):
        """Initialize ES connection"""
        self.host = host
        self.port = port
        self.es = self._connect()
    
    def _connect(self) -> Elasticsearch:
        """Establish connection"""
        try:
            # Use compatible connection settings for ES 8.11.0
            es = Elasticsearch(
                [f"http://{self.host}:{self.port}"]
            )
            info = es.info()
            logger.info(f"Connected to Elasticsearch {info['version']['number']}")
            return es
        except Exception as e:
            logger.error(f"Failed to connect: {e}")
            raise
    
    def create_icpc_index(self, dimension: int):
        """Create ICPC-2 index"""
        index_name = "icpc-2"
        
        if self.es.indices.exists(index=index_name):
            logger.info(f"Deleting existing index: {index_name}")
            self.es.indices.delete(index=index_name)
        
        mapping = {
            "settings": {
                "number_of_shards": 1,
                "number_of_replicas": 0
            },
            "mappings": {
                "properties": {
                    "code": {"type": "keyword"},
                    "preferred_term": {"type": "text"},
                    "short_title": {"type": "text"},
                    "inclusion": {"type": "text"},
                    "exclusion": {"type": "text"},
                    "criteria": {"type": "text"},
                    "full_text": {"type": "text"},
                    "embedding": {
                        "type": "dense_vector",
                        "dims": dimension,
                        "index": True,
                        "similarity": "cosine"
                    }
                }
            }
        }
        
        self.es.indices.create(index=index_name, settings=mapping["settings"], 
                              mappings=mapping["mappings"])
        logger.info(f"Created index: {index_name}")
    
    def create_icd10_index(self, dimension: int):
        """Create ICD-10 index"""
        index_name = "icd-10"
        
        if self.es.indices.exists(index=index_name):
            logger.info(f"Deleting existing index: {index_name}")
            self.es.indices.delete(index=index_name)
        
        mapping = {
            "settings": {
                "number_of_shards": 1,
                "number_of_replicas": 0
            },
            "mappings": {
                "properties": {
                    "code": {"type": "keyword"},
                    "short_description": {"type": "text"},
                    "long_description": {"type": "text"},
                    "nf_exclusion": {"type": "text"},
                    "full_text": {"type": "text"},
                    "embedding": {
                        "type": "dense_vector",
                        "dims": dimension,
                        "index": True,
                        "similarity": "cosine"
                    }
                }
            }
        }
        
        self.es.indices.create(index=index_name, settings=mapping["settings"], 
                              mappings=mapping["mappings"])
        logger.info(f"Created index: {index_name}")
    
    def index_documents(self, index_name: str, documents: List[Dict], batch_size: int = 5000):
        """Bulk index documents"""
        logger.info(f"Indexing {len(documents)} documents to {index_name}")
        
        actions = [
            {
                "_index": index_name,
                "_id": doc.get("_id", str(i)),
                "_source": {k: v for k, v in doc.items() if k != "_id"}
            }
            for i, doc in enumerate(documents)
        ]
        
        with tqdm(total=len(documents), desc=f"Indexing {index_name}", unit="doc", ncols=100) as pbar:
            result = bulk(self.es, actions, chunk_size=batch_size, raise_on_error=False)
            if isinstance(result, tuple):
                success, failed_ops = result
                failed = len(failed_ops) if isinstance(failed_ops, list) else 0
            else:
                success = result
                failed = 0
            pbar.update(len(documents))
        
        logger.info(f"Indexed {success} documents, {failed} failed")
        self.es.indices.refresh(index=index_name)


class DataLoader:
    """Load and prepare data"""
    
    @staticmethod
    def load_icpc2(file_path: str) -> pd.DataFrame:
        """Load ICPC-2 data"""
        logger.info(f"Loading ICPC-2 from {file_path}")
        df = pd.read_excel(file_path, sheet_name='icpc-2e-v6.0')
        logger.info(f"Loaded {len(df)} ICPC-2 codes")
        return df
    
    @staticmethod
    def load_icd10(file_path: str) -> pd.DataFrame:
        """Load ICD-10 data"""
        logger.info(f"Loading ICD-10 from {file_path}")
        df = pd.read_excel(file_path, sheet_name='Valid ICD10 Y2025 & NF Exclude')
        logger.info(f"Loaded {len(df)} ICD-10 codes")
        return df
    
    @staticmethod
    def prepare_icpc_documents(df: pd.DataFrame, embeddings: np.ndarray) -> List[Dict]:
        """Prepare ICPC-2 documents"""
        documents = []
        
        with tqdm(total=len(df), desc="Preparing ICPC-2 docs", unit="doc", ncols=100) as pbar:
            for i, (idx, row) in enumerate(df.iterrows()):
                full_text_parts = [
                    str(row.get('preferred', '')).strip(),
                    str(row.get('shortTitle', '')).strip(),
                    str(row.get('inclusion', '')).strip(),
                    str(row.get('exclusion', '')).strip(),
                ]
                full_text = ' '.join([p for p in full_text_parts if p])
                
                doc = {
                    "_id": f"icpc-{str(row['Code']).strip()}",
                    "code": str(row['Code']).strip(),
                    "preferred_term": str(row.get('preferred', '')).strip(),
                    "short_title": str(row.get('shortTitle', '')).strip(),
                    "inclusion": str(row.get('inclusion', '')).strip() if pd.notna(row.get('inclusion')) else '',
                    "exclusion": str(row.get('exclusion', '')).strip() if pd.notna(row.get('exclusion')) else '',
                    "criteria": str(row.get('criteria', '')).strip() if pd.notna(row.get('criteria')) else '',
                    "full_text": full_text,
                    "embedding": embeddings[i].tolist()
                }
                documents.append(doc)
                pbar.update(1)
        
        logger.info(f"Prepared {len(documents)} ICPC-2 documents")
        return documents
    
    @staticmethod
    def prepare_icd_documents(df: pd.DataFrame, embeddings: np.ndarray) -> List[Dict]:
        """Prepare ICD-10 documents"""
        documents = []
        
        with tqdm(total=len(df), desc="Preparing ICD-10 docs", unit="doc", ncols=100) as pbar:
            for i, (idx, row) in enumerate(df.iterrows()):
                full_text_parts = [
                    str(row.get('SHORT DESCRIPTION (VALID ICD-10 FY2025)', '')).strip(),
                    str(row.get('LONG DESCRIPTION (VALID ICD-10 FY2025)', '')).strip(),
                ]
                full_text = ' '.join([p for p in full_text_parts if p])
                
                doc = {
                    "_id": f"icd-{str(row['CODE']).strip()}",
                    "code": str(row['CODE']).strip(),
                    "short_description": str(row.get('SHORT DESCRIPTION (VALID ICD-10 FY2025)', '')).strip(),
                    "long_description": str(row.get('LONG DESCRIPTION (VALID ICD-10 FY2025)', '')).strip(),
                    "nf_exclusion": str(row.get('NF EXCL', '')).strip() if pd.notna(row.get('NF EXCL')) else '',
                    "full_text": full_text,
                    "embedding": embeddings[i].tolist()
                }
                documents.append(doc)
                pbar.update(1)
        
        logger.info(f"Prepared {len(documents)} ICD-10 documents")
        return documents
