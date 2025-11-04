"""
LLM-based comprehensive analysis of all 100 predictions
Uses Ollama to evaluate accuracy considering format differences and clinical equivalence
"""
import json
import pandas as pd
from pathlib import Path
import time
from tools import LLMTool
from config import OLLAMA_URL, OLLAMA_MODEL, LLM_TEMPERATURE, LLM_MAX_TOKENS, LLM_TIMEOUT

def normalize_icd_code(code):
    """Normalize ICD code for comparison"""
    if not isinstance(code, str):
        return ''
    return code.replace('.', '').strip().upper()

def parse_ground_truth(gt_str):
    """Parse semicolon-separated ground truth codes"""
    if not isinstance(gt_str, str):
        return []
    parts = [normalize_icd_code(p) for p in gt_str.split(';') if p.strip()]
    return parts

def create_llm_evaluation_prompt(icpc_code, icpc_desc, ground_truth_str, predicted_code, confidence, agent_explanation):
    """Create prompt for LLM to evaluate prediction accuracy"""
    
    gt_list = parse_ground_truth(ground_truth_str)
    pred_norm = normalize_icd_code(predicted_code)
    
    prompt = f"""You are a medical coding expert. Evaluate this ICPC-2 to ICD-10 code mapping:

ICPC-2 CODE: {icpc_code}
Description: {icpc_desc}

GROUND TRUTH ICD-10 CODE(S):
{', '.join(gt_list) if gt_list else 'None provided'}

AGENT'S PREDICTION:
ICD-10 Code: {predicted_code} (normalized: {pred_norm})
Confidence: {confidence:.0%}

AGENT'S REASONING:
{agent_explanation}

---

EVALUATE THIS MAPPING:

1. EXACT MATCH CHECK:
   - Is the predicted code "{predicted_code}" (normalized: "{pred_norm}") clinically equivalent to any ground truth code?
   - Consider: format differences (R52.0 vs R520), specificity levels, and code hierarchy

2. CLINICAL ACCURACY:
   - Does the predicted code capture the SAME clinical condition as the ICPC code?
   - Is it medically appropriate for the patient presentation?
   - Rate: Excellent (same diagnosis), Good (related diagnosis, close match), Fair (related but different focus), Poor (wrong diagnosis)

3. FORMAT & SPECIFICITY:
   - Ground truth codes: {', '.join(gt_list) if gt_list else 'Not specified'}
   - Predicted: {predicted_code}
   - Is the predicted code more specific, less specific, or equivalent in scope?

4. CONFIDENCE CALIBRATION:
   - Agent's confidence: {confidence:.0%}
   - Is this confidence level justified by the prediction quality?
   - Overconfident? Underconfident? Appropriately calibrated?

---

PROVIDE YOUR ANALYSIS IN THIS FORMAT:

**EXACT MATCH:** [YES/NO] - [Brief explanation of code equivalence]
**CLINICAL ACCURACY:** [Excellent/Good/Fair/Poor] - [Why this rating]
**TRUE ACCURACY (%):** [0-100] - [Your assessment of prediction quality]
**CONFIDENCE CALIBRATION:** [Overconfident/Underconfident/Appropriate] - [Reasoning]
**SUMMARY:** [1-2 sentence overall assessment of the prediction]"""

    return prompt

def main():
    # Load analysis JSON
    with open('analysis_report.json', 'r') as f:
        analyses = json.load(f)
    
    print("\n" + "="*100)
    print("LLM-BASED ACCURACY ANALYSIS OF ALL 100 PREDICTIONS")
    print("="*100 + "\n")
    
    # Initialize LLM tool
    print("Initializing Ollama LLM...")
    llm = LLMTool(OLLAMA_URL, OLLAMA_MODEL, LLM_TEMPERATURE, LLM_MAX_TOKENS, LLM_TIMEOUT)
    
    # Store results
    llm_analyses = []
    stats = {
        'exact_match': 0,
        'clinical_excellent': 0,
        'clinical_good': 0,
        'clinical_fair': 0,
        'clinical_poor': 0,
        'overconfident': 0,
        'underconfident': 0,
        'appropriately_confident': 0,
        'avg_true_accuracy': 0,
        'total_evaluated': 0
    }
    
    print(f"Processing {len(analyses)} predictions...\n")
    
    for idx, analysis in enumerate(analyses, 1):
        print(f"[{idx}/100] Evaluating {analysis['icpc_code']}...", end='', flush=True)
        
        # Create evaluation prompt
        prompt = create_llm_evaluation_prompt(
            analysis['icpc_code'],
            analysis['icpc_description'],
            '; '.join(analysis['ground_truth_codes']),
            analysis['predicted_code'],
            analysis['confidence'],
            analysis['agent_explanation']
        )
        
        # Call LLM
        try:
            llm_response = llm.call(prompt, temperature=0.2, max_tokens=500)
            
            if not llm_response:
                print(" [SKIPPED - No response]")
                continue
            
            # Parse LLM response
            exact_match = 'YES' in llm_response.upper().split('EXACT MATCH')[1].split('\n')[0] if 'EXACT MATCH' in llm_response else False
            
            # Extract clinical accuracy
            clinical_rating = 'Unknown'
            for rating in ['Excellent', 'Good', 'Fair', 'Poor']:
                if rating in llm_response:
                    clinical_rating = rating
                    break
            
            # Extract true accuracy percentage
            true_accuracy = 0
            if 'TRUE ACCURACY' in llm_response:
                try:
                    acc_line = llm_response.split('TRUE ACCURACY')[1].split('\n')[0]
                    # Extract number from the line
                    import re
                    numbers = re.findall(r'\d+', acc_line)
                    if numbers:
                        true_accuracy = int(numbers[0])
                except:
                    true_accuracy = 0
            
            # Extract confidence calibration
            calibration = 'Unknown'
            for cal in ['Overconfident', 'Underconfident', 'Appropriate']:
                if cal in llm_response:
                    calibration = cal
                    break
            
            # Store analysis
            llm_result = {
                'icpc_code': analysis['icpc_code'],
                'icpc_description': analysis['icpc_description'],
                'ground_truth': ', '.join(analysis['ground_truth_codes']),
                'predicted': analysis['predicted_code'],
                'agent_confidence': analysis['confidence'],
                'exact_match': exact_match,
                'clinical_rating': clinical_rating,
                'true_accuracy': true_accuracy,
                'calibration': calibration,
                'llm_analysis': llm_response[:500]  # Store first 500 chars
            }
            llm_analyses.append(llm_result)
            
            # Update stats
            stats['total_evaluated'] += 1
            if exact_match:
                stats['exact_match'] += 1
            
            if clinical_rating == 'Excellent':
                stats['clinical_excellent'] += 1
            elif clinical_rating == 'Good':
                stats['clinical_good'] += 1
            elif clinical_rating == 'Fair':
                stats['clinical_fair'] += 1
            elif clinical_rating == 'Poor':
                stats['clinical_poor'] += 1
            
            if 'Overconfident' in calibration:
                stats['overconfident'] += 1
            elif 'Underconfident' in calibration:
                stats['underconfident'] += 1
            else:
                stats['appropriately_confident'] += 1
            
            stats['avg_true_accuracy'] += true_accuracy
            
            print(f" [✓ {clinical_rating}] Accuracy: {true_accuracy}%")
            
            # Small delay to avoid overwhelming Ollama
            time.sleep(0.5)
            
        except Exception as e:
            print(f" [ERROR: {str(e)[:50]}]")
            continue
    
    # Calculate averages
    if stats['total_evaluated'] > 0:
        avg_accuracy = stats['avg_true_accuracy'] / stats['total_evaluated']
    else:
        avg_accuracy = 0
    
    # Save detailed results
    with open('llm_analysis_results.json', 'w') as f:
        json.dump(llm_analyses, f, indent=2)
    
    # Generate summary report
    print("\n" + "="*100)
    print("LLM ANALYSIS SUMMARY")
    print("="*100 + "\n")
    
    total = stats['total_evaluated']
    print(f"Total Evaluated: {total}/100\n")
    
    print(f"EXACT MATCHES (Code Equivalence):")
    print(f"  ✓ Exact Match: {stats['exact_match']}/{total} ({stats['exact_match']/total*100:.1f}%)\n")
    
    print(f"CLINICAL ACCURACY RATINGS:")
    print(f"  ★★★ Excellent: {stats['clinical_excellent']}/{total} ({stats['clinical_excellent']/total*100:.1f}%)")
    print(f"  ★★  Good:      {stats['clinical_good']}/{total} ({stats['clinical_good']/total*100:.1f}%)")
    print(f"  ★   Fair:      {stats['clinical_fair']}/{total} ({stats['clinical_fair']/total*100:.1f}%)")
    print(f"  ✗   Poor:      {stats['clinical_poor']}/{total} ({stats['clinical_poor']/total*100:.1f}%)\n")
    
    print(f"CONFIDENCE CALIBRATION:")
    print(f"  ↑ Overconfident:      {stats['overconfident']}/{total} ({stats['overconfident']/total*100:.1f}%)")
    print(f"  ↓ Underconfident:     {stats['underconfident']}/{total} ({stats['underconfident']/total*100:.1f}%)")
    print(f"  ✓ Appropriately Conf: {stats['appropriately_confident']}/{total} ({stats['appropriately_confident']/total*100:.1f}%)\n")
    
    print(f"AVERAGE TRUE ACCURACY: {avg_accuracy:.1f}%\n")
    
    # Classification
    clinical_good_or_better = stats['clinical_excellent'] + stats['clinical_good']
    print(f"OVERALL ASSESSMENT:")
    print(f"  Acceptable Quality (Good or Better): {clinical_good_or_better}/{total} ({clinical_good_or_better/total*100:.1f}%)")
    print(f"  Needs Improvement (Fair or Poor): {total - clinical_good_or_better}/{total} ({(total-clinical_good_or_better)/total*100:.1f}%)\n")
    
    # Top performers
    excellent = [a for a in llm_analyses if a['clinical_rating'] == 'Excellent']
    poor = [a for a in llm_analyses if a['clinical_rating'] == 'Poor']
    
    print(f"TOP PERFORMERS (Excellent Clinical Accuracy):")
    for i, a in enumerate(excellent[:5], 1):
        print(f"  {i}. {a['icpc_code']}: {a['true_accuracy']}% accuracy @ {a['agent_confidence']:.0%} confidence")
    
    print(f"\nWORST PERFORMERS (Poor Clinical Accuracy):")
    for i, a in enumerate(poor[:5], 1):
        print(f"  {i}. {a['icpc_code']}: {a['true_accuracy']}% accuracy @ {a['agent_confidence']:.0%} confidence")
    
    print("\n" + "="*100)
    print("Detailed results saved to: llm_analysis_results.json")
    print("="*100 + "\n")
    
    # Create detailed report
    with open('llm_analysis_report.txt', 'w') as f:
        f.write("="*100 + "\n")
        f.write("COMPREHENSIVE LLM-BASED ACCURACY ANALYSIS (All 100 Predictions)\n")
        f.write("="*100 + "\n\n")
        
        f.write(f"SUMMARY STATISTICS:\n")
        f.write(f"  Total Evaluated: {total}\n")
        f.write(f"  Exact Matches: {stats['exact_match']} ({stats['exact_match']/total*100:.1f}%)\n")
        f.write(f"  Clinical Excellent: {stats['clinical_excellent']} ({stats['clinical_excellent']/total*100:.1f}%)\n")
        f.write(f"  Clinical Good: {stats['clinical_good']} ({stats['clinical_good']/total*100:.1f}%)\n")
        f.write(f"  Clinical Fair: {stats['clinical_fair']} ({stats['clinical_fair']/total*100:.1f}%)\n")
        f.write(f"  Clinical Poor: {stats['clinical_poor']} ({stats['clinical_poor']/total*100:.1f}%)\n")
        f.write(f"  Average True Accuracy: {avg_accuracy:.1f}%\n")
        f.write(f"  Appropriately Calibrated: {stats['appropriately_confident']} ({stats['appropriately_confident']/total*100:.1f}%)\n")
        f.write(f"  Overconfident: {stats['overconfident']} ({stats['overconfident']/total*100:.1f}%)\n")
        f.write(f"  Underconfident: {stats['underconfident']} ({stats['underconfident']/total*100:.1f}%)\n\n")
        
        f.write("="*100 + "\n")
        f.write("DETAILED RESULTS (All 100)\n")
        f.write("="*100 + "\n\n")
        
        for idx, a in enumerate(llm_analyses, 1):
            f.write(f"[{idx}] {a['icpc_code']} - {a['icpc_description']}\n")
            f.write(f"    Ground Truth: {a['ground_truth']}\n")
            f.write(f"    Predicted: {a['predicted']} @ {a['agent_confidence']:.0%} confidence\n")
            f.write(f"    Exact Match: {'YES' if a['exact_match'] else 'NO'}\n")
            f.write(f"    Clinical Rating: {a['clinical_rating']}\n")
            f.write(f"    True Accuracy: {a['true_accuracy']}%\n")
            f.write(f"    Confidence Calibration: {a['calibration']}\n")
            f.write(f"    LLM Assessment: {a['llm_analysis']}\n")
            f.write(f"\n")

if __name__ == '__main__':
    main()
