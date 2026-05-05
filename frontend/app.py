import streamlit as st
import requests
import os
import uuid

API_URL = os.getenv("API_URL", "http://127.0.0.1:8001").rstrip("/")

st.set_page_config(
    page_title="Autonomous Energy Researcher Agent",
    layout="centered",
    page_icon="⚡"
)
st.markdown("""
<style>
.block-container {
    padding-top: 0rem;
    padding-bottom: 1rem;
}
h1 {
    margin-top: 1rem !important:
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<h1 style='text-align: center; color: white; margin-top: 20px:'>
 ⚡️ Autonomous Energy Researcher Agent
</h1>
<p style='text-align: center; color: #dddddd; font-size: 16px'>
Save Energy. Think Smart. Build Sustainable Futures.
</p>
""", unsafe_allow_html=True)

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #1e3c72, #2a5298);
    color: white;
}

/* Main container */
.block-container {
    background: rgba(255, 255, 255, 0.1);
    padding: 2rem;
    border-radius: 15px;
}

/* Input boxes */
textarea, input {
    background-color: white !important;
    color: black !important;
}

/* Buttons */
button {
    background: linear-gradient(45deg, #ff6a00, #ee0979);
    color: white !important;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# ── Document Upload ──────────────────────────────────────────────────────────
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.markdown("<div class='section-label'>📄 Upload Reference Documents (RAG)</div>", unsafe_allow_html=True)
st.caption("Upload energy sector PDFs to enrich research with your own document context.")

uploaded_file = st.file_uploader("Choose a PDF", type=["pdf"], key="doc_upload")

if uploaded_file and st.button("Index Document", key="btn_upload"):
    with st.spinner("Indexing document into vector store..."):
        resp = requests.post(
            f"{API_URL}/upload",
            files={"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")},
            data={"project": "energy-intelligence"},
        )
        if resp.status_code == 200:
            data = resp.json()
            st.markdown(
                f"<div class='upload-success'>✅ <strong>{uploaded_file.name}</strong> indexed — "
                f"{data['chunk_count']} chunks stored.</div>",
                unsafe_allow_html=True
            )
        else:
            st.error(f"Upload failed: {resp.text}")

st.markdown("</div>", unsafe_allow_html=True)

# ── PDF Q&A ──────────────────────────────────────────────────────────────────
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.markdown("<div class='section-label'>💬 Ask Your PDF</div>", unsafe_allow_html=True)
st.caption("Ask questions and get answers directly from your uploaded document.")
pdf_question = st.text_input("Ask something from your PDF")

if st.button("Get Answer from PDF"):
    if not pdf_question or not pdf_question.strip():
        st.warning("Please enter a question")
    else:
        with st.spinner("Searching PDF..."):
            try:
                resp = requests.post(
                    f"{API_URL}/rag/query",
                    data={
                        "question": pdf_question.strip(),
                        "project": "energy-intelligence"
                    }
                )

                if resp.status_code == 200:
                    data = resp.json()
                    st.success("Answer:")
                    st.write(data.get("answer", "No answer found"))
                else:
                    st.error(resp.text)

            except Exception as e:
                st.error(f"Error: {e}")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg.get("sources"):
            st.caption("Sources: " + ", ".join(
                f"{s['source']} chunk {s['chunk_index']}"
                for s in msg["sources"] if s.get("source")
            ))
                    
# ── Research Query ───────────────────────────────────────────────────────────
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.markdown("<div class='section-label'>🔬 Research Query</div>", unsafe_allow_html=True)

query = st.text_area("Enter your energy research topic", height=130, key="query_input")

if st.button("Generate Insight", key="btn_research"):
    if not query.strip():
        st.warning("Please enter a topic first.")
    else:
        with st.spinner("Analyzing global energy signals..."):
            try:
                response = requests.post(
                    f"{API_URL}/research",
                    json={
                        "query": query,
                        "thread_id": st.session_state.thread_id,
                    },
                )
                if response.status_code != 200:
                    st.error(f"Backend Error {response.status_code}")
                    st.write(response.text)
                else:
                    data = response.json()
                    st.markdown(
                        f"""
                        <div class="result-box">
                        <h3>📄 Energy Intelligence Report</h3>
                        <p><strong>Topic:</strong> {data.get("query", query)}</p>
                        <hr>
                        <p>{data.get("result", "No result returned.")}</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    st.markdown("### 🔍 Explore Further")
                    st.write("- Future of renewable energy")
                    st.write("- Solar vs wind energy")
                    st.write("- Energy storage technologies")
                    st.write("- Global energy trends")
            except Exception as e:
                st.error(f"Connection error: {e}")

st.markdown("</div>", unsafe_allow_html=True)

# ── Recent History ───────────────────────────────────────────────────────────
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.markdown("<div class='section-label'>🕘 Recent History</div>", unsafe_allow_html=True)

if st.button("Load History", key="btn_history"):
    resp = requests.get(f"{API_URL}/history")
    if resp.status_code == 200:
        entries = resp.json()
        if not entries:
            st.info("No history yet.")
        for entry in entries:
            with st.expander(f"🔍 {entry['query'][:60]}"):
                text = entry["result"]
                st.write(text[:500] + "..." if len(text) > 500 else text)
    else:
        st.error("Could not load history.")

st.markdown("</div>", unsafe_allow_html=True)