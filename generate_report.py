"""
Generate comprehensive report from evaluation results
"""

import json
import pandas as pd
from pathlib import Path
from datetime import datetime
import sys

def create_report(metrics_file: str, results_file: str):
    """Create a comprehensive evaluation report"""
    
    # Load metrics
    with open(metrics_file, 'r') as f:
        metrics = json.load(f)
    
    # Load results
    results_df = pd.read_csv(results_file)
    
    print("\n" + "="*100)
    print("COMPREHENSIVE ACCURACY EVALUATION REPORT")
    print("="*100)
    
    total = metrics.get("total_samples", 0)
    print(f"\n📊 OVERALL METRICS")
    print("-" * 100)
    print(f"  Total Samples Tested:        {total}")
    print(f"  Errors:                      {metrics.get('errors', 0)}")
    
    print(f"\n📈 ACCURACY RATES")
    print("-" * 100)
    print(f"  Exact Match (Top-1):         {metrics.get('exact_match', 0):4d}/{total} ({metrics.get('exact_match_rate', 0):6.2%})")
    print(f"  Top-3 Candidates:            {metrics.get('top_3_match', 0):4d}/{total} ({metrics.get('top_3_rate', 0):6.2%})")
    print(f"  Top-5 Candidates:            {metrics.get('top_5_match', 0):4d}/{total} ({metrics.get('top_5_rate', 0):6.2%})")
    
    # Confidence statistics
    confidence_scores = metrics.get("confidence_scores", [])
    if confidence_scores:
        print(f"\n📊 CONFIDENCE SCORE STATISTICS")
        print("-" * 100)
        print(f"  Average Confidence:          {metrics.get('avg_confidence', 0):.2%}")
        print(f"  Min Confidence:              {metrics.get('min_confidence', 0):.2%}")
        print(f"  Max Confidence:              {metrics.get('max_confidence', 0):.2%}")
        
        # Confidence buckets
        buckets = {
            '0-20%': len([s for s in confidence_scores if s < 0.2]),
            '20-40%': len([s for s in confidence_scores if 0.2 <= s < 0.4]),
            '40-60%': len([s for s in confidence_scores if 0.4 <= s < 0.6]),
            '60-80%': len([s for s in confidence_scores if 0.6 <= s < 0.8]),
            '80-100%': len([s for s in confidence_scores if s >= 0.8]),
        }
        print(f"\n  Distribution:")
        for bucket, count in buckets.items():
            pct = (count / len(confidence_scores) * 100) if confidence_scores else 0
            bar = '█' * int(pct / 2)
            print(f"    {bucket:8s}: {count:4d} ({pct:5.1f}%) {bar}")
    
    # Per-category breakdown
    by_category = metrics.get("by_category", {})
    if by_category:
        print(f"\n📋 ACCURACY BY ICPC CATEGORY")
        print("-" * 100)
        
        # Sort by category
        sorted_cats = sorted(by_category.items())
        
        # Calculate overall stats by category
        max_total = max((v['total'] for v in by_category.values()), default=0)
        
        print(f"{'Cat':>3} | {'Total':>5} | {'Exact':>5} | {'Exact %':>8} | {'In Top-5':>8} | {'Top-5 %':>8} | Progress")
        print("-" * 100)
        
        for cat, stats in sorted_cats:
            total_cat = stats['total']
            correct_cat = stats['correct']
            top5_cat = stats['candidates_correct']
            
            exact_pct = (correct_cat / total_cat * 100) if total_cat > 0 else 0
            top5_pct = (top5_cat / total_cat * 100) if total_cat > 0 else 0
            
            # Progress bar
            progress = '█' * int(total_cat / max(max_total / 10, 1))
            
            print(f"{cat:3s} | {total_cat:5d} | {correct_cat:5d} | {exact_pct:7.1f}% | {top5_cat:8d} | {top5_pct:7.1f}% | {progress}")
        
        # Totals
        total_all = sum(v['total'] for v in by_category.values())
        correct_all = sum(v['correct'] for v in by_category.values())
        top5_all = sum(v['candidates_correct'] for v in by_category.values())
        
        if total_all > 0:
            exact_pct_all = correct_all / total_all * 100
            top5_pct_all = top5_all / total_all * 100
            print("-" * 100)
            print(f"{'ALL':>3} | {total_all:5d} | {correct_all:5d} | {exact_pct_all:7.1f}% | {top5_all:8d} | {top5_pct_all:7.1f}% |")
    
    # Top mismatches (for debugging)
    print(f"\n⚠️  SAMPLE OF MISMATCHES")
    print("-" * 100)
    
    mismatches = results_df[results_df['exact_match'] == False].head(10)
    for idx, row in mismatches.iterrows():
        print(f"\n  {row['icpc_code']}: {row['icpc_description']}")
        print(f"    Expected: {row['ground_truth_icd']}")
        print(f"    Got:      {row['predicted_icd']} (confidence: {row['confidence']:.0%})")
    
    print("\n" + "="*100 + "\n")


if __name__ == "__main__":
    # Find latest evaluation files
    eval_files = list(Path('.').glob('evaluation_metrics_*.json'))
    if not eval_files:
        print("No evaluation results found!")
        sys.exit(1)
    
    # Get latest
    latest_metrics = max(eval_files, key=lambda p: p.stat().st_mtime)
    # Extract timestamp from filename like evaluation_metrics_20251029_012841.json
    parts = latest_metrics.stem.split('_')
    timestamp = '_'.join(parts[2:])  # Get everything after 'evaluation_metrics_'
    
    latest_results = Path(f'evaluation_results_{timestamp}.csv')
    
    if not latest_results.exists():
        print(f"Results file not found: {latest_results}")
        sys.exit(1)
    
    print(f"\n📁 Loading evaluation results from:")
    print(f"  Metrics: {latest_metrics}")
    print(f"  Results: {latest_results}")
    
    create_report(str(latest_metrics), str(latest_results))
