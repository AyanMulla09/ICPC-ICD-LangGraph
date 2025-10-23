import pytest
import pandas as pd
from utils.dataloader import prepare_icpc_documents

def test_prepare_icpc_documents_empty():
    df = pd.DataFrame(columns=['code','preferred_term','short_title','full_text'])
    docs = prepare_icpc_documents(df, embeddings=[])
    assert isinstance(docs, list)
    assert docs == []
