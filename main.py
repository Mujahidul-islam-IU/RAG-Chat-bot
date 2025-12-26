from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import shutil
from typing import Optional, List
import uvicorn

from document_processor import DocumentProcessor
from vector_store import VectorStore
from llm_handler import LLMHandler
from langchain_rag import LangChainRAG

app = FastAPI(title="RAG Chatbot API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
doc_processor = DocumentProcessor()
vector_store = VectorStore()
llm_handler = LLMHandler()
langchain_rag = LangChainRAG()  # LangChain with memory

# Create uploads directory
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class QueryRequest(BaseModel):
    question: str
    image_base64: Optional[str] = None
    use_langchain: Optional[bool] = True  # Use LangChain by default


class QueryResponse(BaseModel):
    answer: str
    context: str
    sources: list
    chat_history: Optional[List] = []


@app.get("/")
def read_root():
    return {
        "message": "RAG Chatbot API",
        "endpoints": {
            "/upload": "POST - Upload documents",
            "/query": "POST - Ask questions",
            "/docs": "API documentation"
        }
    }


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload and process a document"""
    try:
        # Save uploaded file
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process document
        chunks = doc_processor.process_document(file_path, file.filename)
        
        if not chunks:
            raise HTTPException(status_code=400, detail="No content extracted from file")
        
        # Store in vector database
        file_id = vector_store.add_documents(chunks, file.filename)
        
        return {
            "message": "File uploaded successfully",
            "file_id": file_id,
            "filename": file.filename,
            "chunks_created": len(chunks),
            "file_info": {
                "type": chunks[0]["file_type"],
                "icon": chunks[0]["icon"],
                "size": chunks[0]["file_size"],
                "total_pages": chunks[0].get("total_pages")
            } if chunks else {}
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@app.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """Query the uploaded documents with optional LangChain memory"""
    try:
        # Handle image if provided
        question = request.question
        if request.image_base64:
            image_text = doc_processor.process_image_base64(request.image_base64)
            question = f"{request.question}\n\nText from image: {image_text}"
        
        # Search for relevant context
        results = vector_store.search(question, top_k=3)
        
        if not results:
            return QueryResponse(
                answer="No relevant information found. Please upload documents first.",
                context="",
                sources=[],
                chat_history=[]
            )
        
        # Prepare context
        context = "\n\n".join([r["text"] for r in results])
        sources = [{
            "filename": r["filename"],
            "chunk": r["chunk_id"],
            "icon": r.get("icon", "📎"),
            "file_type": r.get("file_type", "Unknown"),
            "file_size": r.get("file_size", "Unknown"),
            "total_pages": r.get("total_pages")
        } for r in results]
        
        # Get answer using LangChain with memory
        if request.use_langchain:
            answer, chat_history = langchain_rag.get_answer_with_memory(question, results)
        else:
            # Fallback to basic LLM handler (no memory)
            answer = llm_handler.get_answer(question, context)
            chat_history = []
        
        return QueryResponse(
            answer=answer,
            context=context,
            sources=sources,
            chat_history=chat_history
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@app.delete("/clear")
async def clear_database():
    """Clear all uploaded documents and vectors"""
    try:
        vector_store.clear()
        langchain_rag.clear_memory()  # Clear conversation memory
        # Clear upload directory
        for file in os.listdir(UPLOAD_DIR):
            file_path = os.path.join(UPLOAD_DIR, file)
            if os.path.isfile(file_path):
                os.remove(file_path)
        return {"message": "Database and conversation memory cleared successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing database: {str(e)}")


@app.post("/clear-memory")
async def clear_conversation_memory():
    """Clear only the conversation memory (keep documents)"""
    try:
        langchain_rag.clear_memory()
        return {"message": "Conversation memory cleared successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing memory: {str(e)}")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)