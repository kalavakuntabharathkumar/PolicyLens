import os
from .retrieval import HybridRetriever

class PolicyAssistant:
    def __init__(self, documents):
        self.documents = documents
        self.retriever = HybridRetriever(documents)

    @classmethod
    def from_documents(cls, documents):
        return cls(documents)

    def answer(self, question):
        hits = self.retriever.search(question, limit=3)
        if not hits:
            return {"answer": "I couldn't find this in the indexed HR or IT policies. Please contact the relevant policy owner.", "sources": [], "retrieval_mode": "hybrid"}
        context = "\n\n".join(f'[{i+1}] {d["section"]}: {d["text"]}' for i,(d,_) in enumerate(hits))
        generated = self._gemini_answer(question, context)
        if generated:
            answer = generated
        else:
            top = hits[0][0]
            answer = f'Based on **{top["section"]}**, {top["text"][:650]}\n\nThis is a summary of the indexed policy, not an exception approval.'
        sources = [{"source": d["source"], "section": d["section"], "excerpt": d["text"][:260]} for d,_ in hits]
        return {"answer": answer, "sources": sources, "retrieval_mode": "hybrid (BM25 with optional dense reranking)"}

    @staticmethod
    def _gemini_answer(question, context):
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            return None
        try:
            from google import genai
            client = genai.Client(api_key=key)
            prompt = ("Answer only from the policy excerpts. Cite excerpt numbers like [1]. "
                      "If the excerpts do not answer the question, say so. Never invent policy.\n\n"
                      f"Question: {question}\n\nExcerpts:\n{context}")
            response = client.models.generate_content(model="gemini-2.0-flash", contents=prompt)
            return response.text
        except Exception:
            return None
