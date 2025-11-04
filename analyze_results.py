"""
Analyze evaluation results and produce a concise, non-jargon report per sample.
"""
import json
from pathlib import Path
import pandas as pd
from tools import ClassificationMatcher

def normalize_code(code):
    if not isinstance(code, str):
        return ''
    return code.replace('.', '').strip().upper()

def parse_ground_truth(gt_str):
    if not isinstance(gt_str, str):
        return []
    parts = [p.strip() for p in gt_str.split(';') if p.strip()]
    return parts

def analyze_row(row, matcher: ClassificationMatcher):
    icpc = row.get('icpc_code', '')
    icpc_desc = row.get('icpc_description', '')
    gt_raw = row.get('ground_truth_icd', '')
    predicted = row.get('predicted_icd') or ''
    confidence = row.get('confidence', 0.0)
    llm_explanation = row.get('explanation', '')

    gt_list = parse_ground_truth(gt_raw)
    gt_norm = [normalize_code(g) for g in gt_list]
    pred_norm = normalize_code(predicted)

    match = pred_norm in gt_norm if pred_norm and gt_norm else False

    icpc_cat = matcher.get_icpc_classification(icpc)
    pred_cat = matcher.get_icd10_classification(predicted)
    # For ground truth categories, list unique categories of options
    gt_cats = list({(matcher.get_icd10_classification(g) or 'Unknown') for g in gt_list if g})

    # Heuristic analysis
    reasons = []
    if match:
        reasons.append('✓ Prediction matches one of the expected ICD-10 codes')
    else:
        if pred_cat and any(pred_cat == c for c in gt_cats if c):
            reasons.append('~ Different code but falls under the same ICD-10 chapter/category')
        else:
            reasons.append('✗ Predicted code is from a different ICD-10 chapter than expected')

        # specificity check
        if pred_norm and gt_norm:
            # If predicted code is longer than any gt code, it's more specific
            more_specific = any(len(pred_norm) > len(g) for g in gt_norm)
            more_general = any(len(pred_norm) < len(g) for g in gt_norm)
            if more_specific:
                reasons.append('  → Predicted code is more specific (narrower diagnosis)')
            elif more_general:
                reasons.append('  → Predicted code is more general (broader diagnosis)')

    # Compose concise analysis
    analysis = {
        'icpc_code': icpc,
        'icpc_description': icpc_desc,
        'ground_truth_codes': gt_list,
        'predicted_code': predicted,
        'match': match,
        'confidence': confidence,
        'icpc_category': icpc_cat or 'Unknown',
        'predicted_category': pred_cat or 'Unknown',
        'ground_truth_categories': gt_cats or ['Unknown'],
        'agent_explanation': llm_explanation.strip() if llm_explanation else 'No explanation provided',
        'analysis_reasons': reasons
    }
    return analysis


def main():
    # Find latest results CSV
    files = list(Path('.').glob('evaluation_results_*.csv'))
    if not files:
        print('No evaluation results CSV found in the repo root.')
        return
    latest = max(files, key=lambda p: p.stat().st_mtime)
    print(f'Analyzing {latest}')

    df = pd.read_csv(latest)

    matcher = ClassificationMatcher()

    analyses = []
    for _, row in df.iterrows():
        a = analyze_row(row, matcher)
        analyses.append(a)

    # Save concise JSON and text report
    out_json = Path('analysis_report.json')
    out_txt = Path('analysis_report.txt')
    with out_json.open('w', encoding='utf-8') as f:
        json.dump(analyses, f, indent=2, ensure_ascii=False)

    with out_txt.open('w', encoding='utf-8') as f:
        # Summary
        total = len(analyses)
        matches = sum(1 for a in analyses if a['match'])
        same_category = sum(1 for a in analyses if not a['match'] and a['predicted_category'] in a['ground_truth_categories'])
        
        f.write('='*100 + '\n')
        f.write('EVALUATION ANALYSIS REPORT - ALL 100 SAMPLES\n')
        f.write('='*100 + '\n\n')
        f.write(f'Total samples analyzed: {total}\n')
        f.write(f'Exact matches: {matches} ({matches/total:.1%})\n')
        f.write(f'Same category (partial match): {same_category} ({same_category/total:.1%})\n')
        f.write(f'Different category (mismatch): {total - matches - same_category} ({(total-matches-same_category)/total:.1%})\n\n')
        
        f.write('='*100 + '\n')
        f.write('DETAILED ANALYSIS - ALL 100 SAMPLES\n')
        f.write('='*100 + '\n\n')
        
        for idx, a in enumerate(analyses, 1):
            f.write(f"[{idx}] {a['icpc_code']} - {a['icpc_description']}\n")
            f.write(f"    Category: {a['icpc_category']}\n\n")
            
            f.write(f"    Ground Truth: {', '.join(a['ground_truth_codes'])}\n")
            f.write(f"    Categories: {', '.join(a['ground_truth_categories'])}\n\n")
            
            f.write(f"    Agent Prediction: {a['predicted_code']}\n")
            f.write(f"    Category: {a['predicted_category']}\n")
            f.write(f"    Confidence: {a['confidence']:.0%}\n\n")
            
            f.write(f"    Agent's Reasoning:\n")
            # Wrap long explanation text
            exp = a['agent_explanation']
            if len(exp) > 150:
                import textwrap
                for line in textwrap.wrap(exp, width=95):
                    f.write(f"      {line}\n")
            else:
                f.write(f"      {exp}\n")
            f.write('\n')
            
            f.write(f"    Analysis:\n")
            for reason in a['analysis_reasons']:
                f.write(f"      {reason}\n")
            f.write('\n')
            f.write('-'*100 + '\n\n')

    print('Analysis complete. Saved to analysis_report.json and analysis_report.txt')

if __name__ == '__main__':
    main()
