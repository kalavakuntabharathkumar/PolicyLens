from policy_lens.ingest import split_sections
from policy_lens.retrieval import HybridRetriever

def test_sections_keep_headings():
    docs = split_sections("# Leave\nRequest time off in the portal.\n# Devices\nReport lost laptops.", "x.md")
    assert [d["section"] for d in docs] == ["Leave", "Devices"]

def test_retriever_finds_relevant_section():
    docs = [{"source":"x","section":"Password","text":"Enable multi factor authentication and never share passwords."},
            {"source":"x","section":"Leave","text":"Submit annual leave through the portal."}]
    results = HybridRetriever(docs).search("password authentication", 1)
    assert results[0][0]["section"] == "Password"
