import streamlit as st
import io, re, time, json
import google.genai as genai  # Fixed import
from google.genai.types import HarmCategory, HarmBlockThreshold
import PyPDF2
from docx import Document
from pptx import Presentation
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from services.firebase_init import initialize_firebase
from firebase_admin import firestore as _firestore  # Fixed
import os
from google.genai.types import GenerateContentConfig  # Add import at top


st.set_page_config(page_title="Summarizer Lab", layout="wide", initial_sidebar_state="collapsed")

# st.markdown("""
# <style>
# .stApp { background-color: #FAF8F7; color: #1A1A1A; font-family: 'Inter', sans-serif; }
# div.stButton > button { border-radius: 12px; background-color: white; color: black; border: none; height: 3.2em; width: 80%; font-weight: 600; transition: all 0.3s ease; }
# div.stButton > button:hover { background-color: #FF4520; color: white !important; }
# hr { border-top: 1px solid #E0DEDD; }
# .summary-scroll { max-height: 420px; overflow-y: auto; padding: 15px; background-color: #FFFFFF; border-radius: 10px; border: 1px solid #E0DEDD; }
# </style>
# """, unsafe_allow_html=True)

# Auth check
is_logged_in = st.session_state.get('logged_in', False)
if not is_logged_in:
    st.switch_page("pages/login.py")

user_uid = st.session_state.get("user_uid")
firestore_db = initialize_firebase()

if firestore_db is None:
    st.warning("Firebase not configured. Firestore operations are disabled (demo mode).")
    summary_col = None
else:
    summary_col = (
        firestore_db.collection("users")
        .document(user_uid)
        .collection("documents")
        .document("summarized")
        .collection("items")
    )

# Navbar
h_cols = st.columns([2, 0.9, 0.9, 0.9, 1.5, 0.8, 1], vertical_alignment="center")
with h_cols[0]: st.markdown("<h3 style='margin:0;'>🚀 AI Mentor</h3>", unsafe_allow_html=True)
with h_cols[1]: 
    if st.button("PPT 🖼️", use_container_width=True): st.switch_page("pages\\ppt_editor.py")
with h_cols[2]: 
    if st.button("Word 📝", use_container_width=True): st.switch_page("pages\\word_editor.py")
with h_cols[3]: 
    if st.button("Notes 📓", use_container_width=True): st.switch_page("pages\\note.py")
with h_cols[4]: 
    if st.button("Summarizer📝", use_container_width=True): st.switch_page("pages\\Summarizer.py")

with h_cols[6]: 
    if st.button("Logout 🚪", use_container_width=True):
        st.session_state.logged_in = False
        st.switch_page("AIMentor.py")

st.markdown("<hr style='margin:0 0 20px 0; border-top: 1px solid #E0DEDD;'>", unsafe_allow_html=True)

# Session state
if "active_context" not in st.session_state: st.session_state.active_context = ""
if "active_filename" not in st.session_state: st.session_state.active_filename = ""
if "summary_output" not in st.session_state: st.session_state.summary_output = ""
if "assistant_chat" not in st.session_state: st.session_state.assistant_chat = []

# Gemini client with fallback
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    st.error("❌ Set GEMINI_API_KEY environment variable")
    st.stop()

client = genai.Client(api_key=API_KEY)  # Fixed

def safe_generate_content(client, prompt, system_instr="", max_retries=3):
    """Retry with backoff for 503 errors"""
    model_list = ["gemini-2.5-flash", "gemini-1.5-flash-latest", "gemini-1.5-pro"]
    
    for model_name in model_list:
        for attempt in range(max_retries):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=GenerateContentConfig(
                        system_instruction=system_instr
                    )
                    
                )

                return response.text.strip()
            except Exception as e:
                if "503" in str(e) and attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
                if "gemini-1.5-flash" in model_name and "overloaded" in str(e).lower():
                    break  # Try next model
                raise
    return "⚠️ Service temporarily overloaded. Please try again in a moment."

# Helpers
def extract_text_from_any(uploaded_file):
    name = uploaded_file.name.lower()
    text = ""
    if name.endswith(".pdf"):
        reader = PyPDF2.PdfReader(uploaded_file)
        text = "\n".join([p.extract_text() or "" for p in reader.pages])
    elif name.endswith(".docx"):
        doc = Document(uploaded_file)
        text = "\n".join([p.text for p in doc.paragraphs])
    elif name.endswith(".pptx"):
        prs = Presentation(uploaded_file)
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text + " "
    return text.strip()

def call_research_ai(prompt, context):
    system = "You are an academic research assistant. Answer clearly and concisely based ONLY on the provided context."
    return safe_generate_content(client, prompt, f"{system}\n\nContext:\n{context[:18000]}")

def generate_summary_pdf(summary_text):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [Paragraph(line, styles["Normal"]) for line in summary_text.split("\n")]
    doc.build(story)
    buffer.seek(0)
    return buffer

def shorten_title(title, max_len=40):
    if len(title) <= max_len: return title
    return title[:max_len].rsplit(" ", 1)[0] + "..."

def store_summary_chunks(summary_doc_ref, summary_text):
    chunks_col = summary_doc_ref.collection("chunks")
    paragraphs = [p.strip() for p in summary_text.split("\n") if len(p.strip()) >= 50]
    for idx, p in enumerate(paragraphs):
        chunks_col.add({"text": p, "embedding": [], "order": idx})

def load_user_summaries():
    if not summary_col: return []
    docs = (summary_col.order_by("created_at", direction=_firestore.Query.DESCENDING).stream())
    return [{"id": d.id, **d.to_dict()} for d in docs]

def generate_title_from_content(content):
    prompt = "Generate a short, clear academic title (max 8 words) for this document:\n\n" + content[:3000]
    return safe_generate_content(client, prompt)

# Main UI
col_left, col_right = st.columns([2, 1], gap="large")

with col_left:
    st.title("📑 Summarizer Lab")
    with st.container(border=True):
        file = st.file_uploader("📎 Attach PDF / DOCX / PPTX", type=["pdf", "docx", "pptx"])
        if file and st.button("📥 Attach", use_container_width=True):
            with st.spinner("Reading document..."):
                content = extract_text_from_any(file)
                if content:
                    st.session_state.active_context = content
                    st.session_state.active_filename = file.name
                    st.session_state.summary_output = ""
                    st.success(f"✅ Attached: {file.name}")

    if st.session_state.active_context:
        if st.button("✨ Generate Summary", type="primary", use_container_width=True):
            with st.spinner("Generating summary..."):
                st.session_state.summary_output = call_research_ai(
                    "Provide a structured summary with Abstract, Key Findings, and Technical Implications.",
                    st.session_state.active_context
                )

    if st.session_state.summary_output:
        st.markdown("### 📄 Summary")
        st.markdown(f"<div class='summary-scroll'>{st.session_state.summary_output}</div>", unsafe_allow_html=True)

        pdf_buffer = generate_summary_pdf(st.session_state.summary_output)
        c1, c2 = st.columns(2)
        with c1:
            st.download_button("📥 Download PDF", pdf_buffer, "summary.pdf", "application/pdf", use_container_width=True)
        with c2:
            if st.button("🧹 Clear Summary", use_container_width=True):
                for key in ["active_context", "active_filename", "summary_output", "assistant_chat"]:
                    st.session_state.pop(key, None)
                st.rerun()

with col_right:
    st.title("🤖 AI Assistant")
    st.caption("Instant doubt clarification from the attached document")
    if not st.session_state.active_context:
        st.info("📎 Attach a document from the left panel to begin.")
    else:
        chat_box = st.container(height=420)
        with chat_box:
            for msg in st.session_state.assistant_chat:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

        question = st.chat_input("Ask a question about this document")
        if question:
            st.session_state.assistant_chat.append({"role": "user", "content": question})
            with st.spinner("Thinking..."):
                answer = call_research_ai(question, st.session_state.active_context)
                st.session_state.assistant_chat.append({"role": "assistant", "content": answer})
            st.rerun()

# Sidebar: History
with st.sidebar:
    st.subheader("📂 Summary History")
    summaries = load_user_summaries()
    if summaries:
        title_map = {f"{i+1}. {shorten_title(s.get('title', 'Untitled'))}": s["id"] for i, s in enumerate(summaries)}
        selected = st.selectbox("Past Summaries", title_map.keys())
        if st.button("📂 Load Summary"):
            st.session_state.active_summary_id = title_map[selected]
            st.rerun()

    if st.button("🗑️ Clear All Summaries"):
        if summary_col:
            for doc in summary_col.stream():
                for c in doc.reference.collection("chunks").stream():
                    c.reference.delete()
                doc.reference.delete()
            st.session_state.pop("active_summary_id", None)
            st.rerun()
        else:
            st.info("Demo mode: nothing to delete.")

# Auto-save summary (runs after generation)
if st.session_state.summary_output and summary_col:
    doc_title = generate_title_from_content(st.session_state.summary_output)
    summary_doc_ref = summary_col.document()
    summary_doc_ref.set({
        "title": doc_title,
        "created_at": _firestore.SERVER_TIMESTAMP,
        "source": "summarizer"
    })
    store_summary_chunks(summary_doc_ref, st.session_state.summary_output)
    st.session_state.active_summary_id = summary_doc_ref.id
    st.success("💾 Summary auto-saved!")
