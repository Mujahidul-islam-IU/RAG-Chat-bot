# 🤖 RAG Chatbot - Excel Technologies Assignment

A production-ready Retrieval-Augmented Generation (RAG) chatbot with Docker deployment.

## ✨ Features

- **Multi-Format Documents**: PDF, DOCX, TXT, Images (OCR), CSV, SQLite
- **AI Powered**: Groq LLM (llama-3.3-70b-versatile)
- **Conversation Memory**: LangChain integration
- **Vector Search**: FAISS similarity search
- **Web Interface**: Streamlit UI
- **Docker Ready**: One-command deployment

## 🚀 Quick Start

### Prerequisites
- Docker Desktop ([Download](https://www.docker.com/products/docker-desktop))
- Groq API Key ([Get Free](https://console.groq.com/))

### Run with Docker
```bash
# 1. Clone repository
git clone https://github.com/Mujahidul-islam-IU/RAG-Chat-bot.git
cd rag-chatbot

# 2. Create .env file
echo "GROQ_API_KEY=your_groq_api_key_here" > .env

# 3. Start application
docker-compose up --build

# 4. Access application
# UI:  http://localhost:8501
# API: http://localhost:8000
```

## 📖 Usage

1. **Upload Document**: Click "Browse files" and upload PDF/DOCX/TXT/Image/CSV/DB
2. **Ask Questions**: Type in chat box
3. **Get Answers**: AI responds with sources
4. **Conversation**: Bot remembers context across questions

## 🏗️ Architecture
```
User → Streamlit UI → FastAPI → Document Processor
                              → Vector Store (FAISS)
                              → LangChain (Memory)
                              → Groq LLM → Answer
```

## 📁 Project Structure
```
chat-bot/
├── main.py                 # FastAPI backend
├── document_processor.py   # Document parsing
├── vector_store.py         # FAISS vector database
├── llm_handler.py          # Groq LLM integration
├── langchain_rag.py        # Conversation memory
├── streamlit_app.py        # Web UI
├── requirements.txt        # Dependencies
├── Dockerfile              # Docker config (API)
├── Dockerfile.streamlit    # Docker config (UI)
├── docker-compose.yml      # Docker orchestration
└── README.md               # This file
```

## 🎯 Key Technologies

- FastAPI
- FAISS
- LangChain
- Groq LLM
- Streamlit
- Docker
- Tesseract OCR

## 🐛 Troubleshooting

**Port already in use:**
```bash
docker-compose down
docker-compose up
```

**Build fails:**
```bash
docker-compose down
docker-compose up --build --force-recreate
```