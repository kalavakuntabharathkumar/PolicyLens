# PolicyLens — HR and IT Policy Assistant

A small retrieval-augmented policy assistant for internal HR and IT documents. It uses section-aware Markdown ingestion, BM25 retrieval, optional Sentence Transformers embeddings, and an optional Gemini response layer. The Streamlit UI displays the document sections used for each answer.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Set `GEMINI_API_KEY` to enable Gemini-generated answers. Without a key, the app returns a clearly labelled extractive summary. The retrieval layer works without external credentials.

## Evaluation
```bash
python -m pip install pytest
pytest -q
python evaluation/evaluate.py
```
`evaluation/questions.json` contains 40 labelled questions. The evaluator reports top-3 section hit rate for the included sample corpus. The historical 70% to 85% improvement described in the project brief should be treated as a target until reproduced on the original labelled set; this sample corpus is not evidence of that claim.

## Design notes
- Headings define chunks so policy sections remain intact.
- BM25 provides a predictable lexical baseline; dense similarity is blended in when Sentence Transformers is installed.
- Gemini is instructed to answer only from retrieved excerpts and to decline unsupported questions.
- When ChromaDB and Sentence Transformers are available, section embeddings are upserted into an in-memory Chroma collection. The lexical BM25 path remains available without either package.
