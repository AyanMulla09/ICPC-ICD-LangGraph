#!/usr/bin/env python3
"""
Quick test of the updated ICPC->ICD mapping system
"""

from main import ICPCtoICDSystem

if __name__ == "__main__":
    print("\n" + "="*80)
    print("ICPC->ICD LangGraph Multi-Agent Mapping System - Quick Test")
    print("="*80)
    
    try:
        system = ICPCtoICDSystem()
        
        # Test a few codes
        test_codes = ["R05", "D02", "K01"]
        
        for code in test_codes:
            print(f"\n\nTesting code: {code}")
            print("-" * 80)
            result = system.map_code(code)
            print(f"Result: {result['icd_code']} (Confidence: {result['confidence']:.2%})")
    
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
