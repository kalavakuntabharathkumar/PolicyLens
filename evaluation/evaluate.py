import json
from pathlib import Path
from policy_lens.ingest import load_documents
from policy_lens.retrieval import HybridRetriever

root = Path(__file__).resolve().parents[1]
questions = json.loads((root/"evaluation/questions.json").read_text())
retriever = HybridRetriever(load_documents(root/"data/policies"))
hits = sum(1 for item in questions
           if any(doc["section"] == item["expected_section"]
                  for doc,_ in retriever.search(item["question"], 3)))
print(f"Top-3 section hit rate: {hits}/{len(questions)} = {hits/len(questions):.1%}")
