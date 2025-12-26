import os
import base64
from typing import List, Dict
from datetime import datetime
import PyPDF2
import docx
import pandas as pd
import sqlite3
from PIL import Image
import pytesseract
import io


class DocumentProcessor:
    def __init__(self, chunk_size=500, chunk_overlap=50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # File type icons and metadata
        self.file_type_info = {
            '.pdf': {'icon': '📄', 'type': 'PDF Document'},
            '.docx': {'icon': '📝', 'type': 'Word Document'},
            '.txt': {'icon': '📃', 'type': 'Text File'},
            '.jpg': {'icon': '🖼️', 'type': 'JPEG Image'},
            '.jpeg': {'icon': '🖼️', 'type': 'JPEG Image'},
            '.jfif': {'icon': '🖼️', 'type': 'JPEG Image'},
            '.png': {'icon': '🖼️', 'type': 'PNG Image'},
            '.csv': {'icon': '📊', 'type': 'CSV File'},
            '.db': {'icon': '🗄️', 'type': 'SQLite Database'}
        }
    
    def process_document(self, file_path: str, filename: str) -> List[Dict]:
        """Process different document types and return chunks with metadata"""
        ext = os.path.splitext(filename)[1].lower()
        
        # Get file metadata
        file_size = os.path.getsize(file_path)
        upload_time = datetime.now().isoformat()
        file_info = self.file_type_info.get(ext, {'icon': '📎', 'type': 'Unknown'})
        
        # Extract text based on file type
        if ext == '.pdf':
            text, page_count = self._extract_pdf(file_path)
        elif ext == '.docx':
            text = self._extract_docx(file_path)
            page_count = None
        elif ext == '.txt':
            text = self._extract_txt(file_path)
            page_count = None
        elif ext in ['.jpg', '.jpeg', '.png']:
            text = self._extract_image(file_path)
            page_count = None
        elif ext == '.csv':
            text = self._extract_csv(file_path)
            page_count = None
        elif ext == '.db':
            text = self._extract_sqlite(file_path)
            page_count = None
        else:
            raise ValueError(f"Unsupported file type: {ext}")
        
        # Create chunks with enhanced metadata
        chunks = self._create_chunks(
            text, 
            filename, 
            ext,
            file_size,
            upload_time,
            file_info,
            page_count
        )
        return chunks
    
    def _extract_pdf(self, file_path: str) -> tuple:
        """Extract text from PDF and return text + page count"""
        text = ""
        page_count = 0
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                page_count = len(pdf_reader.pages)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            print(f"Error extracting PDF: {e}")
        return text, page_count
    
    def _extract_docx(self, file_path: str) -> str:
        """Extract text from DOCX"""
        try:
            doc = docx.Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            return text
        except Exception as e:
            print(f"Error extracting DOCX: {e}")
            return ""
    
    def _extract_txt(self, file_path: str) -> str:
        """Extract text from TXT"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            print(f"Error extracting TXT: {e}")
            return ""
    
    def _extract_image(self, file_path: str) -> str:
        """Extract text from image using OCR"""
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            print(f"Error extracting image: {e}")
            # Return a message instead of empty string
            return "Image uploaded successfully. OCR text extraction requires Tesseract to be installed. Install from: https://github.com/UB-Mannheim/tesseract/wiki"
    
    def _extract_csv(self, file_path: str) -> str:
        """Extract text from CSV"""
        try:
            df = pd.read_csv(file_path)
            text = f"CSV Data:\n{df.to_string()}"
            return text
        except Exception as e:
            print(f"Error extracting CSV: {e}")
            return ""
    
    def _extract_sqlite(self, file_path: str) -> str:
        """Extract text from SQLite database"""
        try:
            conn = sqlite3.connect(file_path)
            cursor = conn.cursor()
            
            # Get all table names
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            
            text = "Database Contents:\n\n"
            for table in tables:
                table_name = table[0]
                text += f"\n--- Table: {table_name} ---\n"
                df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
                text += df.to_string() + "\n"
            
            conn.close()
            return text
        except Exception as e:
            print(f"Error extracting SQLite: {e}")
            return ""
    
    def process_image_base64(self, base64_string: str) -> str:
        """Process base64 encoded image"""
        try:
            # Remove header if present
            if ',' in base64_string:
                base64_string = base64_string.split(',')[1]
            
            # Decode and process
            image_data = base64.b64decode(base64_string)
            image = Image.open(io.BytesIO(image_data))
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            print(f"Error processing base64 image: {e}")
            return "Image received. OCR requires Tesseract installation."
    
    def _create_chunks(self, text: str, filename: str, ext: str, file_size: int, 
                       upload_time: str, file_info: dict, page_count: int = None) -> List[Dict]:
        """Split text into chunks with enhanced metadata"""
        if not text or len(text.strip()) == 0:
            return []
        
        chunks = []
        words = text.split()
        
        # Format file size
        if file_size < 1024:
            size_str = f"{file_size} B"
        elif file_size < 1024 * 1024:
            size_str = f"{file_size / 1024:.1f} KB"
        else:
            size_str = f"{file_size / (1024 * 1024):.1f} MB"
        
        for i in range(0, len(words), self.chunk_size - self.chunk_overlap):
            chunk_words = words[i:i + self.chunk_size]
            chunk_text = " ".join(chunk_words)
            
            chunk_metadata = {
                "text": chunk_text,
                "filename": filename,
                "chunk_id": len(chunks),
                "file_type": file_info['type'],
                "icon": file_info['icon'],
                "file_size": size_str,
                "upload_time": upload_time,
                "extension": ext
            }
            
            # Add page count for PDFs
            if page_count:
                chunk_metadata["total_pages"] = page_count
            
            chunks.append(chunk_metadata)
        
        return chunks