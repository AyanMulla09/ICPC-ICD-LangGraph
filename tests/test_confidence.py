import pytest
from tools import ValidationTool

class _FakeEmbedder:
    def __init__(self, dim=4):
        self.dimension = dim
    def encode(self, texts):
        # deterministic simple embeddings: map each char to ord sum
        out = []
        for t in texts:
            s = sum(ord(c) for c in str(t)) % 100
            out.append([float(s)] * self.dimension)
        return out

def test_calculate_confidence_boost():
    e = _FakeEmbedder()
    vt = ValidationTool(e)
    # semantic, validation, llm
    base = vt.calculate_confidence(0.8, 0.7, 0.6, classification_match=False, classification_weight=0.1)
    boosted = vt.calculate_confidence(0.8, 0.7, 0.6, classification_match=True, classification_weight=0.1)
    assert 0 <= base <= 1
    assert boosted >= base
