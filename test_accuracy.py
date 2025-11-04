"""
Test script to evaluate ICPC->ICD mapping agents against ground truth CSV
"""

import logging
import pandas as pd
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple
from collections import defaultdict

from main import ICPCtoICDSystem

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AccuracyEvaluator:
    """Evaluate agent performance against ground truth"""
    
    def __init__(self, ground_truth_path: str, exclude_categories: List[str] = None):
        """Initialize evaluator with ground truth data"""
        logger.info(f"Loading ground truth from {ground_truth_path}")
        
        # Load ground truth
        df = pd.read_excel(ground_truth_path)
        
        # Filter to only rows with both ICPC code and ICD10 mapping
        df = df[df['Code'].notna() & df['icd10'].notna()].copy()
        
        # Clean up codes (remove leading zeros, standardize format)
        df['Code'] = df['Code'].str.strip().str.upper()
        df['icd10'] = df['icd10'].str.strip().str.upper()
        
        # Exclude specified categories (e.g., ['A'] for unspecified)
        if exclude_categories:
            for cat in exclude_categories:
                df = df[~df['Code'].str.startswith(cat)].copy()
            logger.info(f"Excluded categories: {exclude_categories}")
        
        self.ground_truth = df
        self.total_samples = len(df)
        
        logger.info(f"Loaded {self.total_samples} ground truth mappings")
        
        # Initialize system
        logger.info("Initializing ICPC->ICD System...")
        try:
            self.system = ICPCtoICDSystem()
            logger.info("System initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize system: {e}")
            raise
        
        # Results storage
        self.results = []
        self.metrics = {
            "exact_match": 0,
            "top_1_match": 0,
            "top_3_match": 0,
            "top_5_match": 0,
            "errors": 0,
            "confidence_scores": [],
            "by_category": defaultdict(lambda: {"total": 0, "correct": 0, "candidates_correct": 0})
        }
    
    def normalize_code(self, code: str) -> str:
        """Normalize code for comparison"""
        if not code:
            return ""
        code = str(code).strip().upper()
        # Remove dots for comparison
        code_normalized = code.replace(".", "")
        return code_normalized
    
    def check_match(self, predicted: str, ground_truth_str: str) -> bool:
        """Check if predicted matches any code in ground truth (handles multiple codes separated by semicolon)"""
        pred_norm = self.normalize_code(predicted)
        
        # Handle multiple ground truth codes separated by semicolon
        if isinstance(ground_truth_str, str) and ';' in ground_truth_str:
            truth_codes = [self.normalize_code(c) for c in ground_truth_str.split(';')]
            return pred_norm in truth_codes
        else:
            truth_norm = self.normalize_code(ground_truth_str)
            return pred_norm == truth_norm
    
    def run_evaluation(self, sample_size: int = None, skip_errors: bool = True) -> Dict:
        """Run evaluation on ground truth data"""
        
        sample_data = self.ground_truth.head(sample_size) if sample_size else self.ground_truth
        total_to_test = len(sample_data)
        
        logger.info(f"\n{'='*80}")
        logger.info(f"Starting evaluation on {total_to_test} samples")
        logger.info(f"{'='*80}\n")
        
        for idx, (_, row) in enumerate(sample_data.iterrows(), 1):
            icpc_code = row['Code']
            ground_truth_icd = row['icd10']
            
            logger.info(f"[{idx}/{total_to_test}] Testing {icpc_code} -> {ground_truth_icd}")
            
            try:
                # Map code using agent system
                result = self.system.map_code(icpc_code)
                
                if result.get('errors'):
                    logger.warning(f"  Errors: {result['errors']}")
                    self.metrics["errors"] += 1
                    if skip_errors:
                        continue
                
                predicted_icd = result.get('icd_code')
                confidence = result.get('confidence', 0)
                candidates = result.get('candidates', [])
                
                # Get ICPC category for breakdown
                icpc_category = icpc_code[0] if icpc_code else "Unknown"
                self.metrics["by_category"][icpc_category]["total"] += 1
                
                # Check if exact match
                exact_match = self.check_match(predicted_icd, ground_truth_icd)
                in_top_3 = False
                in_top_5 = False
                
                if exact_match:
                    self.metrics["exact_match"] += 1
                    self.metrics["top_1_match"] += 1
                    self.metrics["by_category"][icpc_category]["correct"] += 1
                    self.metrics["by_category"][icpc_category]["candidates_correct"] += 1
                else:
                    # Check if in top candidates
                    candidate_codes = [c['code'] for c in candidates]
                    
                    if any(self.check_match(c, ground_truth_icd) for c in candidate_codes[:3]):
                        self.metrics["top_3_match"] += 1
                        in_top_3 = True
                        self.metrics["by_category"][icpc_category]["candidates_correct"] += 1
                    
                    if any(self.check_match(c, ground_truth_icd) for c in candidate_codes[:5]):
                        self.metrics["top_5_match"] += 1
                        in_top_5 = True
                        if not in_top_3:  # Only count if not already in top-3
                            self.metrics["by_category"][icpc_category]["candidates_correct"] += 1
                
                self.metrics["confidence_scores"].append(confidence)
                
                # Store result
                self.results.append({
                    "icpc_code": icpc_code,
                    "ground_truth_icd": ground_truth_icd,
                    "predicted_icd": predicted_icd,
                    "exact_match": exact_match,
                    "in_top_3": in_top_3,
                    "in_top_5": in_top_5,
                    "confidence": confidence,
                    "explanation": result.get('explanation', ''),
                    "candidates": candidates,
                    "icpc_description": row.get('preferred', '')
                })
                
                # Log result
                match_str = "✓" if exact_match else "✗"
                logger.info(f"  {match_str} Predicted: {predicted_icd}, Confidence: {confidence:.2%}")
                
            except Exception as e:
                logger.error(f"  Exception during mapping: {e}", exc_info=True)
                self.metrics["errors"] += 1
                self.results.append({
                    "icpc_code": icpc_code,
                    "ground_truth_icd": ground_truth_icd,
                    "predicted_icd": None,
                    "exact_match": False,
                    "confidence": 0.0,
                    "error": str(e)
                })
        
        return self.get_metrics()
    
    def get_metrics(self) -> Dict:
        """Calculate and return evaluation metrics"""
        if not self.results:
            return self.metrics
        
        total_valid = len(self.results)
        
        self.metrics["total_samples"] = total_valid
        self.metrics["exact_match_rate"] = self.metrics["exact_match"] / total_valid if total_valid > 0 else 0
        self.metrics["top_1_rate"] = self.metrics["top_1_match"] / total_valid if total_valid > 0 else 0
        self.metrics["top_3_rate"] = self.metrics["top_3_match"] / total_valid if total_valid > 0 else 0
        self.metrics["top_5_rate"] = self.metrics["top_5_match"] / total_valid if total_valid > 0 else 0
        
        if self.metrics["confidence_scores"]:
            scores = self.metrics["confidence_scores"]
            self.metrics["avg_confidence"] = sum(scores) / len(scores)
            self.metrics["min_confidence"] = min(scores)
            self.metrics["max_confidence"] = max(scores)
        
        return self.metrics
    
    def print_summary(self):
        """Print evaluation summary"""
        print("\n" + "="*80)
        print("EVALUATION SUMMARY")
        print("="*80)
        
        metrics = self.metrics
        total = metrics.get("total_samples", 0)
        
        if total == 0:
            print("No samples evaluated")
            return
        
        print(f"\nTotal Samples: {total}")
        print(f"Errors: {metrics['errors']}")
        
        print(f"\nAccuracy Metrics:")
        print(f"  Exact Match (Top-1):  {metrics['exact_match']:4d}/{total} ({metrics['exact_match_rate']:6.2%})")
        print(f"  Top-3 Match:          {metrics['top_3_match']:4d}/{total} ({metrics['top_3_rate']:6.2%})")
        print(f"  Top-5 Match:          {metrics['top_5_match']:4d}/{total} ({metrics['top_5_rate']:6.2%})")
        
        if metrics.get("confidence_scores"):
            print(f"\nConfidence Score Statistics:")
            print(f"  Average:  {metrics['avg_confidence']:.2%}")
            print(f"  Min:      {metrics['min_confidence']:.2%}")
            print(f"  Max:      {metrics['max_confidence']:.2%}")
        
        print(f"\nAccuracy by ICPC Category:")
        for category in sorted(metrics['by_category'].keys()):
            cat_metrics = metrics['by_category'][category]
            total_cat = cat_metrics['total']
            correct_cat = cat_metrics['correct']
            candidates_correct = cat_metrics['candidates_correct']
            
            if total_cat > 0:
                acc_rate = correct_cat / total_cat
                candidates_rate = candidates_correct / total_cat
                print(f"  {category}: {correct_cat:3d}/{total_cat:3d} exact ({acc_rate:6.2%}) | "
                      f"{candidates_correct:3d}/{total_cat:3d} in top-5 ({candidates_rate:6.2%})")
        
        print("\n" + "="*80)
    
    def save_results(self, output_dir: str = "."):
        """Save results to CSV and JSON"""
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save detailed results to CSV
        results_df = pd.DataFrame(self.results)
        csv_path = output_dir / f"evaluation_results_{timestamp}.csv"
        results_df.to_csv(csv_path, index=False)
        logger.info(f"Results saved to {csv_path}")
        
        # Save metrics to JSON
        metrics_copy = dict(self.metrics)
        # Convert defaultdict to regular dict for JSON serialization
        metrics_copy['by_category'] = {k: dict(v) for k, v in metrics_copy['by_category'].items()}
        
        json_path = output_dir / f"evaluation_metrics_{timestamp}.json"
        with open(json_path, 'w') as f:
            json.dump(metrics_copy, f, indent=2, default=str)
        logger.info(f"Metrics saved to {json_path}")
        
        return csv_path, json_path


def main():
    """Main evaluation entry point"""
    
    ground_truth_file = "icpc-2e-v7.0(1).xlsx"
    
    if not Path(ground_truth_file).exists():
        logger.error(f"Ground truth file not found: {ground_truth_file}")
        return
    
    # Create evaluator, excluding category A (unspecified/general)
    evaluator = AccuracyEvaluator(ground_truth_file, exclude_categories=['A'])
    
    # Run evaluation
    # Set sample_size to test on subset (e.g., 20, 50, 100)
    # Set to None to test on all samples in remaining categories
    sample_size = 100  # Test 100 diverse codes from B, D, F, H, K, L, N, P, R, S, T, U, W, X, Y, Z
    
    logger.info(f"\nRunning evaluation on {sample_size} diverse samples (excluding category A)")
    
    try:
        metrics = evaluator.run_evaluation(sample_size=sample_size, skip_errors=True)
        evaluator.print_summary()
        
        # Save results
        csv_path, json_path = evaluator.save_results()
        logger.info(f"\nResults saved:")
        logger.info(f"  CSV: {csv_path}")
        logger.info(f"  JSON: {json_path}")
        
    except Exception as e:
        logger.error(f"Evaluation failed: {e}", exc_info=True)


if __name__ == "__main__":
    main()
