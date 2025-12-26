import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from langchain_huggingface import HuggingFaceEmbeddings
from typing import List, Dict
import pickle
import os
from langchain_community.vectorstores import FAISS
from langchain_community.vectorstores import FAISS as LangChainFAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document


class VectorStore:
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
        self.dimension = 384  # Dimension of all-MiniLM-L6-v2
        self.index = faiss.IndexFlatL2(self.dimension)
        self.documents = []
        self.index_file = "faiss_index.bin"
        self.docs_file = "documents.pkl"
        
        # LangChain components
        self.langchain_embeddings = HuggingFaceEmbeddings(model_name=model_name)
        self.langchain_vectorstore = None
        
        # Load existing index if available
        self._load_index()
    
    def add_documents(self, chunks: List[Dict], filename: str) -> str:
        """Add document chunks to vector store"""
        if not chunks:
            return None
        
        # Generate embeddings
        texts = [chunk["text"] for chunk in chunks]
        embeddings = self.model.encode(texts)
        
        # Add to FAISS index
        self.index.add(np.array(embeddings).astype('float32'))
        
        # Store documents
        self.documents.extend(chunks)
        
        # Update LangChain vector store
        self._update_langchain_vectorstore()
        
        # Save index
        self._save_index()
        
        return filename
    
    def _update_langchain_vectorstore(self):
        """Update LangChain FAISS vectorstore for retrieval chains"""
        if not self.documents:
            return
        
        # Convert to LangChain Documents
        langchain_docs = [
            Document(
                page_content=doc["text"],
                metadata={
                    "filename": doc["filename"],
                    "chunk_id": doc["chunk_id"],
                    "file_type": doc.get("file_type", "Unknown"),
                    "icon": doc.get("icon", "📎")
                }
            ) for doc in self.documents
        ]
        
        # Create LangChain FAISS vectorstore
        self.langchain_vectorstore = FAISS.from_documents(
            langchain_docs,
            self.langchain_embeddings
        )
    
    def get_langchain_retriever(self, search_type="similarity", k=3):
        """
        Get LangChain retriever for advanced search strategies
        search_type: 'similarity' or 'mmr' (Maximum Marginal Relevance)
        """
        if not self.langchain_vectorstore:
            return None
        
        return self.langchain_vectorstore.as_retriever(
            search_type=search_type,
            search_kwargs={"k": k}
        )
    
    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """Search for similar documents"""
        if self.index.ntotal == 0:
            return []
        
        # Generate query embedding
        query_embedding = self.model.encode([query])
        
        # Search
        distances, indices = self.index.search(
            np.array(query_embedding).astype('float32'), 
            min(top_k, self.index.ntotal)
        )
        
        # Get results
        results = []
        for idx in indices[0]:
            if idx < len(self.documents):
                results.append(self.documents[idx])
        
        return results
    
    def clear(self):
        """Clear all data"""
        self.index = faiss.IndexFlatL2(self.dimension)
        self.documents = []
        self.langchain_vectorstore = None
        self._save_index()
    
    def _save_index(self):
        """Save FAISS index and documents to disk"""
        try:
            faiss.write_index(self.index, self.index_file)
            with open(self.docs_file, 'wb') as f:
                pickle.dump(self.documents, f)
        except Exception as e:
            print(f"Error saving index: {e}")
    
    def _load_index(self):
        """Load FAISS index and documents from disk"""
        try:
            if os.path.exists(self.index_file) and os.path.exists(self.docs_file):
                self.index = faiss.read_index(self.index_file)
                with open(self.docs_file, 'rb') as f:
                    self.documents = pickle.load(f)
                # Rebuild LangChain vectorstore
                self._update_langchain_vectorstore()
        except Exception as e:
            print(f"Error loading index: {e}")
            self.index = faiss.IndexFlatL2(self.dimension)
            self.documents = []