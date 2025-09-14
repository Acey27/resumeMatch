import os
import PyPDF2
import docx
from typing import Optional, Dict, Any
import re

class ResumeProcessor:
    """Service for processing and extracting text from resume files."""
    
    SUPPORTED_EXTENSIONS = ['.pdf', '.docx', '.doc', '.txt']
    
    def __init__(self):
        self.max_file_size = 10 * 1024 * 1024  # 10MB limit
    
    def is_supported_file(self, filename: str) -> bool:
        """Check if the file format is supported."""
        file_ext = os.path.splitext(filename)[1].lower()
        return file_ext in self.SUPPORTED_EXTENSIONS
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from a PDF file."""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from a DOCX file."""
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"Error extracting text from DOCX: {str(e)}")
    
    def extract_text_from_txt(self, file_path: str) -> str:
        """Extract text from a TXT file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read().strip()
        except Exception as e:
            raise Exception(f"Error reading TXT file: {str(e)}")
    
    def extract_text(self, file_path: str) -> str:
        """Extract text from a resume file based on its format."""
        if not os.path.exists(file_path):
            raise Exception("File does not exist")
        
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_ext in ['.docx', '.doc']:
            return self.extract_text_from_docx(file_path)
        elif file_ext == '.txt':
            return self.extract_text_from_txt(file_path)
        else:
            raise Exception(f"Unsupported file format: {file_ext}")
    
    def process_resume(self, file_path: str) -> Dict[str, Any]:
        """Process a resume file and return extracted text with metadata."""
        try:
            text = self.extract_text(file_path)
            
            metadata = {
                "filename": os.path.basename(file_path),
                "file_size": os.path.getsize(file_path),
                "text_length": len(text),
                "word_count": len(text.split()) if text else 0
            }
            
            return {
                "success": True,
                "error": None,
                "text": text,
                "metadata": metadata
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "text": "",
                "metadata": {}
            }