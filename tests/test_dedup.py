from main import ICPCtoICDSystem

def test_dedup_alternatives_simple():
    system = ICPCtoICDSystem()
    # craft fake candidates to test dedup behaviour
    candidates = [
        {'code':'A01','_score':0.9},
        {'code':'A01','_score':0.85},
        {'code':'B02','_score':0.8}
    ]
    out = system._dedupe_and_score_alternatives(candidates)
    # expect unique codes only
    codes = [c['code'] for c in out]
    assert codes == ['A01','B02']
