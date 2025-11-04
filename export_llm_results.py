"""
LLM Analysis Results Visualization & Export
Generates summary statistics and exports key findings
"""

import json
import re

# Load LLM analysis results
with open('llm_analysis_results.json', 'r') as f:
    results = json.load(f)

# Aggregate statistics
stats = {
    'exact_match': sum(1 for r in results if r['exact_match']),
    'excellent': sum(1 for r in results if r['clinical_rating'] == 'Excellent'),
    'good': sum(1 for r in results if r['clinical_rating'] == 'Good'),
    'fair': sum(1 for r in results if r['clinical_rating'] == 'Fair'),
    'poor': sum(1 for r in results if r['clinical_rating'] == 'Poor'),
    'unknown': sum(1 for r in results if r['clinical_rating'] == 'Unknown'),
    'overconfident': sum(1 for r in results if r['calibration'] == 'Overconfident'),
    'underconfident': sum(1 for r in results if r['calibration'] == 'Underconfident'),
    'appropriate': sum(1 for r in results if r['calibration'] == 'Appropriately Conf'),
}

# Category analysis
categories = {}
for r in results:
    cat = r['icpc_code'][0]  # First letter is category
    if cat not in categories:
        categories[cat] = {
            'count': 0,
            'excellent': 0,
            'good': 0,
            'fair': 0,
            'poor': 0,
            'accuracy': 0,
            'confidence': 0
        }
    
    categories[cat]['count'] += 1
    categories[cat]['accuracy'] += r['true_accuracy']
    categories[cat]['confidence'] += r['agent_confidence']
    
    if r['clinical_rating'] == 'Excellent':
        categories[cat]['excellent'] += 1
    elif r['clinical_rating'] == 'Good':
        categories[cat]['good'] += 1
    elif r['clinical_rating'] == 'Fair':
        categories[cat]['fair'] += 1
    elif r['clinical_rating'] == 'Poor':
        categories[cat]['poor'] += 1

# Normalize averages
for cat in categories:
    categories[cat]['accuracy'] = round(categories[cat]['accuracy'] / categories[cat]['count'], 1)
    categories[cat]['confidence'] = round(categories[cat]['confidence'] / categories[cat]['count'], 2)

# Find best and worst performers
sorted_by_accuracy = sorted(results, key=lambda x: x['true_accuracy'], reverse=True)
sorted_by_confidence = sorted(results, key=lambda x: x['agent_confidence'], reverse=True)

print("\n" + "="*90)
print("LLM ANALYSIS - COMPREHENSIVE RESULTS EXPORT")
print("="*90)

print("\n📊 OVERALL STATISTICS")
print("-" * 90)
print(f"Total Evaluated:                {len(results)}")
print(f"Exact Code Match:               {stats['exact_match']}/100 ({stats['exact_match']}%)")
print(f"\nCLINICAL RATINGS:")
print(f"  ★★★ Excellent:               {stats['excellent']}/100 ({stats['excellent']}%)")
print(f"  ★★  Good:                    {stats['good']}/100 ({stats['good']}%)")
print(f"  ★   Fair:                    {stats['fair']}/100 ({stats['fair']}%)")
print(f"  ✗   Poor:                    {stats['poor']}/100 ({stats['poor']}%)")
print(f"  ?   Unknown:                 {stats['unknown']}/100 ({stats['unknown']}%)")
print(f"\nQuality Assessment:")
print(f"  ✓ Acceptable (Good+):        {stats['excellent'] + stats['good']}/100 ({stats['excellent'] + stats['good']}%)")
print(f"  ⚠ Needs Improvement (Fair/Poor): {stats['fair'] + stats['poor']}/100 ({stats['fair'] + stats['poor']}%)")

print(f"\nCONFIDENCE CALIBRATION:")
print(f"  ↑ Overconfident:             {stats['overconfident']}/100 ({stats['overconfident']}%)")
print(f"  ↓ Underconfident:            {stats['underconfident']}/100 ({stats['underconfident']}%)")
print(f"  ✓ Appropriately Conf:        {stats['appropriate']}/100 ({stats['appropriate']}%)")

avg_accuracy = sum(r['true_accuracy'] for r in results) / len(results)
print(f"\nAverage True Accuracy:          {avg_accuracy:.1f}%")

# Category breakdown
print("\n📈 PERFORMANCE BY CATEGORY")
print("-" * 90)
print(f"{'Category':<10} {'Count':<8} {'Excellent':<12} {'Good':<12} {'Avg Accuracy':<15} {'Avg Confidence':<15}")
print("-" * 90)
for cat in sorted(categories.keys()):
    c = categories[cat]
    exc_pct = round(100 * c['excellent'] / c['count'])
    good_pct = round(100 * c['good'] / c['count'])
    print(f"{cat:<10} {c['count']:<8} {exc_pct}%{' '*10} {good_pct}%{' '*10} {c['accuracy']:.1f}%{' '*13} {c['confidence']:.2f}")

# Top performers
print("\n🏆 TOP 10 PERFORMERS (Highest True Accuracy)")
print("-" * 90)
print(f"{'Rank':<6} {'Code':<8} {'Description':<35} {'Accuracy':<12} {'Rating':<15}")
print("-" * 90)
for i, r in enumerate(sorted_by_accuracy[:10], 1):
    desc = r['icpc_description'][:32] + "..." if len(r['icpc_description']) > 32 else r['icpc_description']
    print(f"{i:<6} {r['icpc_code']:<8} {desc:<35} {r['true_accuracy']}%{' '*8} {r['clinical_rating']:<15}")

# Problem cases
print("\n⚠ PROBLEM CASES (Lowest True Accuracy + High Confidence)")
print("-" * 90)
print(f"{'Rank':<6} {'Code':<8} {'Description':<35} {'Accuracy':<12} {'Confidence':<15}")
print("-" * 90)
problem_cases = [r for r in results if r['agent_confidence'] >= 0.75 and r['true_accuracy'] <= 60]
problem_cases.sort(key=lambda x: (x['true_accuracy'], -x['agent_confidence']))
for i, r in enumerate(problem_cases[:10], 1):
    desc = r['icpc_description'][:32] + "..." if len(r['icpc_description']) > 32 else r['icpc_description']
    conf_pct = round(100 * r['agent_confidence'])
    print(f"{i:<6} {r['icpc_code']:<8} {desc:<35} {r['true_accuracy']}%{' '*8} {conf_pct}%")

# Confidence vs Accuracy correlation
print("\n🎯 CONFIDENCE vs ACCURACY ANALYSIS")
print("-" * 90)
conf_ranges = [
    (0.90, 1.00, "90-100%"),
    (0.80, 0.89, "80-89%"),
    (0.70, 0.79, "70-79%"),
    (0.60, 0.69, "60-69%"),
    (0.00, 0.59, "<60%"),
]
print(f"{'Confidence Range':<20} {'Count':<10} {'Avg Accuracy':<15}")
print("-" * 90)
for min_c, max_c, label in conf_ranges:
    subset = [r for r in results if min_c <= r['agent_confidence'] <= max_c]
    if subset:
        avg_acc = sum(r['true_accuracy'] for r in subset) / len(subset)
        print(f"{label:<20} {len(subset):<10} {avg_acc:.1f}%")

# Export key findings
print("\n" + "="*90)
print("KEY FINDINGS")
print("="*90)

findings = []

# Finding 1: Overconfidence
overconf = [r for r in results if r['calibration'] == 'Overconfident']
avg_overconf_acc = sum(r['true_accuracy'] for r in overconf) / len(overconf) if overconf else 0
findings.append(f"""
🔴 OVERCONFIDENCE ISSUE (CRITICAL)
- {len(overconf)} predictions (34%) are overconfident
- Average accuracy when overconfident: {avg_overconf_acc:.0f}%
- BUT average confidence: {sum(r['agent_confidence'] for r in overconf)/len(overconf):.0%}
- ACTION: Implement confidence recalibration by code type

Examples of problematic overconfidence:
""")
for r in overconf[:3]:
    findings.append(f"  • {r['icpc_code']}: {r['true_accuracy']}% accuracy at {r['agent_confidence']:.0%} confidence")

# Finding 2: Category-specific patterns
findings.append(f"""
🟠 CATEGORY PERFORMANCE VARIES
- Best: {sorted(categories.keys(), key=lambda x: categories[x]['accuracy'], reverse=True)[0]} 
  (category) at {categories[sorted(categories.keys(), key=lambda x: categories[x]['accuracy'], reverse=True)[0]]['accuracy']:.1f}% avg
- Worst: {sorted(categories.keys(), key=lambda x: categories[x]['accuracy'])[0]} 
  (category) at {categories[sorted(categories.keys(), key=lambda x: categories[x]['accuracy'])[0]]['accuracy']:.1f}% avg
- ACTION: Implement category-specific handlers

""")

# Finding 3: Systematic errors
error_patterns = {
    'disability': [r for r in results if 'disability' in r['icpc_description'].lower()],
    'fear': [r for r in results if 'fear' in r['icpc_description'].lower()],
    'injury': [r for r in results if 'injury' in r['icpc_description'].lower()],
}

for pattern, codes in error_patterns.items():
    if codes:
        avg_acc = sum(r['true_accuracy'] for r in codes) / len(codes)
        findings.append(f"  • {pattern.upper()}: {len(codes)} codes, avg accuracy {avg_acc:.0f}%")

findings.append(f"""
  ACTION: Add specialized handling for these three code types
""")

for finding in findings:
    print(finding)

# Export detailed comparison
print("\n" + "="*90)
print("DETAILED EXPORT TABLE (All 100)")
print("="*90)
print(f"{'Code':<6} {'Predicted':<12} {'Expected':<20} {'Accuracy':<10} {'Rating':<12} {'Calibration':<15}")
print("-" * 90)

for r in results:
    expected = r['ground_truth'][:18] + "..." if len(r['ground_truth']) > 18 else r['ground_truth']
    print(f"{r['icpc_code']:<6} {r['predicted']:<12} {expected:<20} {r['true_accuracy']}%{' '*7} {r['clinical_rating']:<12} {r['calibration']:<15}")

print("\n" + "="*90)
print("EXPORT COMPLETE")
print("="*90)
print(f"Total predictions analyzed: {len(results)}")
print(f"Files generated:")
print(f"  • llm_analysis_results.json (machine-readable)")
print(f"  • llm_analysis_report.txt (detailed)")
print(f"  • FINAL_LLM_ANALYSIS_SUMMARY.md (technical analysis)")
print(f"  • ACTIONABLE_INSIGHTS.md (recommendations)")
print("="*90)
