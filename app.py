import streamlit as st
from policy_lens.assistant import PolicyAssistant
from policy_lens.ingest import load_documents

st.set_page_config(page_title="PolicyLens", page_icon="📘", layout="wide")
st.title("PolicyLens")
st.caption("HR and IT policy answers with traceable document references")
with st.sidebar:
    st.header("Knowledge base")
    uploaded = st.file_uploader("Add policy documents", type=["txt", "md"], accept_multiple_files=True)
    if st.button("Load sample policies", use_container_width=True):
        docs = load_documents("data/policies")
        st.session_state["assistant"] = PolicyAssistant.from_documents(docs)
        st.success(f"Loaded {len(docs)} policy sections.")
    if uploaded:
        docs = [{"source": f.name, "text": f.getvalue().decode("utf-8", errors="replace")} for f in uploaded]
        if st.button("Index uploaded files"):
            st.session_state["assistant"] = PolicyAssistant.from_documents(docs)
            st.success(f"Indexed {len(docs)} files.")
    st.divider()
    st.write("Answers are limited to the indexed policy material.")
if "assistant" not in st.session_state:
    docs = load_documents("data/policies")
    st.session_state["assistant"] = PolicyAssistant.from_documents(docs)
assistant = st.session_state["assistant"]
question = st.text_input("Ask an HR or IT policy question", placeholder="How do I request annual leave?")
if st.button("Ask PolicyLens", type="primary", disabled=not question.strip()):
    answer = assistant.answer(question)
    st.session_state["last_answer"] = answer
if "last_answer" in st.session_state:
    result = st.session_state["last_answer"]
    st.markdown(result["answer"])
    if result["sources"]:
        st.subheader("Sources")
        for source in result["sources"]:
            st.caption(f'{source["source"]} · {source["section"]}')
            st.write(source["excerpt"])
    st.caption(f'Retrieval mode: {result["retrieval_mode"]}')
