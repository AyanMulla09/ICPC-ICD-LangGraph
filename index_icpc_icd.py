"""
Indexing script for ICPC-2 and ICD-10 codes
Run this once to populate Elasticsearch indices
"""

import argparse
import logging
import sys
import time
from pathlib import Path

from config import EMBEDDING_MODEL, ES_HOST, ES_PORT
from indexing import EmbeddingModel, ElasticsearchManager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Run indexing"""
    parser = argparse.ArgumentParser(
        description="Index ICPC-2 and ICD-10 codes into Elasticsearch"
    )
    parser.add_argument(
        "--icpc-file",
        type=str,
        default="../Build/ICPC-2+en+V6.0+oICD.xlsx",
        help="Path to ICPC-2 Excel file"
    )
    parser.add_argument(
        "--icd-file",
        type=str,
        default="../Build/section111validicd10-jan2025_0.xlsx",
        help="Path to ICD-10 Excel file"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=5000,
        help="Batch size for indexing"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force re-creation of indices (delete and recreate)"
    )
    parser.add_argument(
        "--seed-sample",
        action="store_true",
        help="Seed a small sample dataset into Elasticsearch for testing"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run through loading and embedding steps but skip bulk indexing"
    )
    
    args = parser.parse_args()
    
    # Verify files unless we're seeding sample data
    if not args.seed_sample:
        for file_path in [args.icpc_file, args.icd_file]:
            if not Path(file_path).exists():
                logger.error(f"File not found: {file_path}")
                sys.exit(1)
    
    logger.info("="*100)
    logger.info("ICPC-2 to ICD-10 Indexing Pipeline")
    logger.info("="*100)
    logger.info(f"Elasticsearch: {ES_HOST}:{ES_PORT}")
    logger.info(f"Embedding Model: {EMBEDDING_MODEL}")
    logger.info(f"Batch Size: {args.batch_size}")
    logger.info("="*100)
    
    try:
        # Step 1: Initialize embedding model
        logger.info("\n[Step 1/6] Initializing embedding model...")
        start = time.time()
        embedder = EmbeddingModel(EMBEDDING_MODEL)
        logger.info(f" Model loaded ({embedder.dimension}-dimensional) in {time.time()-start:.1f}s")

        # Step 2: Connect to Elasticsearch
        logger.info("\n[Step 2/6] Connecting to Elasticsearch...")
        start = time.time()
        es_manager = ElasticsearchManager(ES_HOST, ES_PORT, embedder=embedder)
        logger.info(f" Connected in {time.time()-start:.1f}s")

        # Step 3: Create indices (skip if already present with documents)
        logger.info("\n[Step 3/6] Creating indices if missing or empty...")
        start = time.time()

        try:
            icpc_count = es_manager.index_doc_count('icpc-2')
        except Exception:
            icpc_count = 0

        try:
            icd_count = es_manager.index_doc_count('icd-10')
        except Exception:
            icd_count = 0

        # Handle force flag
        if args.force:
            logger.info("  --force: Deleting and recreating indices")
            if es_manager.index_exists('icpc-2'):
                es_manager.es.indices.delete(index='icpc-2')
            if es_manager.index_exists('icd-10'):
                es_manager.es.indices.delete(index='icd-10')
            es_manager.create_index('icpc-2', dim=embedder.dimension)
            es_manager.create_index('icd-10', dim=embedder.dimension)
        else:
            if icpc_count == 0:
                logger.info("  Creating ICPC-2 index (was missing or empty)")
                es_manager.create_index('icpc-2', dim=embedder.dimension)
            else:
                logger.info(f"  Skipping ICPC-2 index creation (already exists: {icpc_count} docs)")

            if icd_count == 0:
                logger.info("  Creating ICD-10 index (was missing or empty)")
                es_manager.create_index('icd-10', dim=embedder.dimension)
            else:
                logger.info(f"  Skipping ICD-10 index creation (already exists: {icd_count} docs)")

        logger.info(f" Indices checked/created in {time.time()-start:.1f}s")

        # Optionally seed a tiny sample dataset for testing
        if args.seed_sample:
            logger.info("\n[SEED] Seeding sample ICPC and ICD documents into Elasticsearch...")
            from utils.sample_data import sample_icpc_docs, sample_icd_docs
            icpc_docs = sample_icpc_docs()
            icd_docs = sample_icd_docs()

            # Ensure indices exist
            es_manager.create_index('icpc-2', dim=embedder.dimension)
            es_manager.create_index('icd-10', dim=embedder.dimension)

            # Add embeddings for each document
            for d in icpc_docs:
                text = d.get('full_text') or d.get('preferred_term') or ''
                d['embedding'] = embedder.encode([text])[0]
            for d in icd_docs:
                text = d.get('full_text') or d.get('preferred_term') or ''
                d['embedding'] = embedder.encode([text])[0]

            # Bulk index
            es_manager.bulk_index('icpc-2', icpc_docs)
            es_manager.bulk_index('icd-10', icd_docs)
            logger.info("   Sample data indexed")
        else:
            # Perform full dataset indexing using DataLoader
            try:
                from utils.dataloader import DataLoader
                # ICPC indexing
                logger.info("\n[INDEX] Preparing ICPC-2 full dataset for indexing...")
                icpc_df = DataLoader.load_icpc2(args.icpc_file)
                icpc_texts = []
                for idx, row in icpc_df.iterrows():
                    text_parts = [
                        str(row.get('preferred', '')).strip(),
                        str(row.get('shortTitle', '')).strip(),
                        str(row.get('inclusion', '')).strip(),
                        str(row.get('exclusion', '')).strip(),
                    ]
                    full_text = ' '.join([p for p in text_parts if p])
                    icpc_texts.append(full_text if full_text else str(row.get('Code')))

                logger.info(f"  Generating {len(icpc_texts)} ICPC embeddings...")
                icpc_embeddings = embedder.embed(icpc_texts, batch_size=args.batch_size)
                icpc_docs = DataLoader.prepare_icpc_documents(icpc_df, icpc_embeddings)
                if args.dry_run:
                    logger.info(f"  --dry-run: Prepared {len(icpc_docs)} ICPC docs (skipping bulk index)")
                else:
                    es_manager.index_documents('icpc-2', icpc_docs, batch_size=args.batch_size)

                # ICD indexing
                logger.info("\n[INDEX] Preparing ICD-10 full dataset for indexing...")
                icd_df = DataLoader.load_icd10(args.icd_file)
                icd_texts = []
                for idx, row in icd_df.iterrows():
                    text_parts = [
                        str(row.get('SHORT DESCRIPTION (VALID ICD-10 FY2025)', '')).strip(),
                        str(row.get('LONG DESCRIPTION (VALID ICD-10 FY2025)', '')).strip(),
                    ]
                    full_text = ' '.join([p for p in text_parts if p])
                    icd_texts.append(full_text if full_text else str(row.get('CODE')))

                logger.info(f"  Generating {len(icd_texts)} ICD embeddings...")
                icd_embeddings = embedder.embed(icd_texts, batch_size=args.batch_size)
                icd_docs = DataLoader.prepare_icd_documents(icd_df, icd_embeddings)
                if args.dry_run:
                    logger.info(f"  --dry-run: Prepared {len(icd_docs)} ICD docs (skipping bulk index)")
                else:
                    es_manager.index_documents('icd-10', icd_docs, batch_size=args.batch_size)

                logger.info("   Full dataset indexing complete (ICPC + ICD)")
            except Exception as full_e:
                logger.error(f"   Full dataset indexing failed or skipped: {full_e}")

        # Step 5: Inform about indexing (we are not performing full dataset indexing here)
        logger.info("\n[Step 5/6] Indexing step completed (sample/index creation performed if requested)")

        # Step 6: Verify
        logger.info("\n[Step 6/6] Verifying...")
        try:
            icpc_count = es_manager.index_doc_count('icpc-2')
            icd_count = es_manager.index_doc_count('icd-10')
            logger.info(f" ICPC-2: {icpc_count:,} documents")
            logger.info(f" ICD-10: {icd_count:,} documents")
        except Exception:
            logger.info(" Verification skipped (Elasticsearch client may be unavailable)")

        logger.info("\n" + "="*100)
        logger.info(" INDEXING COMPLETE ")
        logger.info("="*100)
        try:
            logger.info(f"Total indexed: {icpc_count + icd_count:,} medical codes")
        except Exception:
            pass
        logger.info("Ready for mapping!")
        logger.info("="*100)

    except Exception as e:
        logger.error(f" Indexing failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
