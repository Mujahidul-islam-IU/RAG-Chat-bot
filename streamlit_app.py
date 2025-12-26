import streamlit as st
import requests
import json
from pathlib import Path
import os


API_URL = os.getenv("API_URL", "http://api:8000")

# Page Configuration
st.set_page_config(
    page_title="RAG Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #4CAF50;
        color: white;
        border-radius: 5px;
        padding: 0.5rem;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
    .upload-text {
        font-size: 0.9rem;
        color: #666;
    }
    .success-box {
        padding: 1rem;
        border-radius: 5px;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        margin: 1rem 0;
    }
    .error-box {
        padding: 1rem;
        border-radius: 5px;
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        margin: 1rem 0;
    }
    .info-box {
        padding: 1rem;
        border-radius: 5px;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'uploaded_files' not in st.session_state:
    st.session_state.uploaded_files = []

# Header
st.title("🤖 RAG Chatbot")
st.markdown("### Upload documents and ask questions!")

# Sidebar
with st.sidebar:
    st.header("📁 Document Management")
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Upload a document",
        type=['pdf', 'docx', 'txt', 'jpg', 'jpeg', 'jfif', 'png', 'csv', 'db'],
        help="Supported formats: PDF, DOCX, TXT, JPG, JPEG, PNG, CSV, SQLite DB"
    )
    
    if uploaded_file:
        if st.button("📤 Upload Document"):
            with st.spinner("Uploading and processing..."):
                try:
                    files = {'file': (uploaded_file.name, uploaded_file, uploaded_file.type)}
                    response = requests.post(f"{API_URL}/upload", files=files)
                    
                    if response.status_code == 200:
                        result = response.json()
                        file_info = result.get('file_info', {})
                        st.session_state.uploaded_files.append({
                            'filename': result['filename'],
                            'chunks': result['chunks_created'],
                            'icon': file_info.get('icon', '📎'),
                            'type': file_info.get('type', 'Unknown'),
                            'size': file_info.get('size', 'Unknown'),
                            'pages': file_info.get('total_pages')
                        })
                        st.success(f"✅ {result['filename']} uploaded successfully!")
                        st.info(f"📊 Created {result['chunks_created']} chunks")
                        if file_info.get('total_pages'):
                            st.info(f"📄 Total pages: {file_info['total_pages']}")
                    else:
                        st.error(f"❌ Upload failed: {response.json().get('detail', 'Unknown error')}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
    
    # Display uploaded files
    st.markdown("---")
    st.subheader("📚 Uploaded Documents")
    if st.session_state.uploaded_files:
        for idx, file_info in enumerate(st.session_state.uploaded_files):
            pages_info = f" • {file_info['pages']} pages" if file_info.get('pages') else ""
            st.markdown(f"""
            <div class="info-box">
                <strong>{file_info.get('icon', '📎')} {file_info['filename']}</strong><br>
                <small>Type: {file_info.get('type', 'Unknown')} • Size: {file_info.get('size', 'Unknown')}{pages_info}</small><br>
                <small>Chunks: {file_info['chunks']}</small>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No documents uploaded yet")
    
    # Clear database button
    st.markdown("---")
    col_clear1, col_clear2 = st.columns(2)
    
    with col_clear1:
        if st.button("🗑️ Clear Docs", type="secondary", use_container_width=True):
            if st.session_state.uploaded_files:
                try:
                    response = requests.delete(f"{API_URL}/clear")
                    if response.status_code == 200:
                        st.session_state.uploaded_files = []
                        st.session_state.chat_history = []
                        st.success("✅ Cleared!")
                        st.rerun()
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
    
    with col_clear2:
        if st.button("💭 Clear Chat", type="secondary", use_container_width=True):
            try:
                response = requests.post(f"{API_URL}/clear-memory")
                if response.status_code == 200:
                    st.session_state.chat_history = []
                    st.success("✅ Memory cleared!")
                    st.rerun()
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    # API Status
    st.markdown("---")
    st.subheader("🔌 API Status")
    try:
        response = requests.get(API_URL, timeout=2)
        if response.status_code == 200:
            st.success("✅ Connected")
        else:
            st.error("❌ API Error")
    except:
        st.error("❌ API not running")
        st.caption("Run: `python main.py`")

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.header("💬 Ask Questions")
    
    # Chat container
    chat_container = st.container()
    
    # Display chat history
    with chat_container:
        for chat in st.session_state.chat_history:
            with st.chat_message("user"):
                st.write(chat['question'])
            with st.chat_message("assistant"):
                st.write(chat['answer'])
                if chat.get('sources'):
                    with st.expander("📄 Sources"):
                        for source in chat['sources']:
                            icon = source.get('icon', '📎')
                            file_type = source.get('file_type', 'Unknown')
                            pages = f" • Page count: {source['total_pages']}" if source.get('total_pages') else ""
                            st.caption(f"{icon} **{source['filename']}** (Chunk {source['chunk']}) • {file_type}{pages}")
    
    # Question input
    question = st.chat_input("Ask a question about your documents...")
    
    if question:
        if not st.session_state.uploaded_files:
            st.warning("⚠️ Please upload a document first!")
        else:
            with st.spinner("🤔 Thinking..."):
                try:
                    # Send query to API
                    payload = {"question": question}
                    response = requests.post(f"{API_URL}/query", json=payload)
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        # Add to chat history
                        st.session_state.chat_history.append({
                            'question': question,
                            'answer': result['answer'],
                            'sources': result.get('sources', [])
                        })
                        
                        # Rerun to show new message
                        st.rerun()
                    else:
                        st.error(f"❌ Query failed: {response.json().get('detail', 'Unknown error')}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")

with col2:
    st.header("ℹ️ Information")
    
    st.markdown("""
    <div class="info-box">
        <strong>How to use:</strong><br>
        1. Upload documents using the sidebar<br>
        2. Wait for processing to complete<br>
        3. Ask questions in the chat<br>
        4. Get AI-powered answers!
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="info-box">
        <strong>🧠 LangChain Features:</strong><br>
        ✅ Conversation Memory<br>
        ✅ Context-Aware Answers<br>
        ✅ Multi-turn Dialogue<br>
        ✅ Smart Retrieval
    </div>
    """, unsafe_allow_html=True)
    
    # Statistics
    st.markdown("---")
    st.subheader("📊 Statistics")
    st.metric("Documents Uploaded", len(st.session_state.uploaded_files))
    st.metric("Questions Asked", len(st.session_state.chat_history))
    
    total_chunks = sum(f['chunks'] for f in st.session_state.uploaded_files)
    st.metric("Total Chunks", total_chunks)

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <small>RAG Chatbot powered by FastAPI, FAISS & Groq LLM</small>
    </div>
""", unsafe_allow_html=True)