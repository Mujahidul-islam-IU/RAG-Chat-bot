import requests

BASE_URL = "http://localhost:8000"

# Create test file
with open("sample.txt", "w") as f:
    f.write("""
    AI RAG System Documentation
    
    This is a Retrieval-Augmented Generation system.
    It uses FastAPI for the web framework.
    FAISS is used for vector similarity search.
    Groq provides the LLM API for generating answers.
    The system supports PDF, DOCX, TXT, images, CSV, and SQLite files.
    """)

print("📤 Uploading document...")
files = {'file': open('sample.txt', 'rb')}
response = requests.post(f"{BASE_URL}/upload", files=files)
print(response.json())

print("\n💬 Asking question...")
query = {"question": "What is FAISS used for in this system?"}
response = requests.post(f"{BASE_URL}/query", json=query)
result = response.json()

print(f"\n✅ Answer: {result['answer']}")
print(f"\n📚 Sources: {result['sources']}")