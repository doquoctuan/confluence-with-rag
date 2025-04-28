import os
import re
from bs4 import BeautifulSoup
import PyPDF2
import docx
from typing import Dict, Any

class DocumentProcessor:
    @staticmethod
    def clean_html_content(html_content: str) -> str:
        """Clean HTML content to extract plain text"""
        soup = BeautifulSoup(html_content, 'html.parser')
        text = soup.get_text(separator=' ', strip=True)
        # Remove extra whitespaces
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    @staticmethod
    def process_json_document(document: Dict[str, Any]) -> Dict[str, Any]:
        """Process a document from a JSON file and extract clean text"""
        if 'BODY' in document:
            html_content = document['BODY']
            clean_text = DocumentProcessor.clean_html_content(html_content)
            
            return {
                'title': document.get('TITLE', 'Untitled'),
                'space_key': document.get('SPACEKEY', 'Unknown'),
                'content': clean_text,
                'source': 'json_import'
            }
        return None
    
    @staticmethod
    def process_confluence_page(page_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a Confluence page and extract clean text"""
        if 'body' in page_data and 'storage' in page_data['body']:
            html_content = page_data['body']['storage']['value']
            clean_text = DocumentProcessor.clean_html_content(html_content)
            
            return {
                'id': page_data['id'],
                'title': page_data['title'],
                'type': 'page',
                'url': page_data['_links']['webui'],
                'content': clean_text,
                'last_modified': page_data['version']['when']
            }
        return None
    
    @staticmethod
    def process_pdf(file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page_num in range(len(pdf_reader.pages)):
                text += pdf_reader.pages[page_num].extract_text() + " "
        return text
    
    @staticmethod
    def process_docx(file_path: str) -> str:
        """Extract text from DOCX file"""
        doc = docx.Document(file_path)
        return " ".join([paragraph.text for paragraph in doc.paragraphs])
    
    @staticmethod
    def process_txt(file_path: str) -> str:
        """Extract text from TXT file"""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
            return file.read()
    
    @staticmethod
    def process_attachment(file_path: str) -> str:
        """Process different file types"""
        extension = os.path.splitext(file_path)[1].lower()
        
        if extension == '.pdf':
            return DocumentProcessor.process_pdf(file_path)
        elif extension == '.docx':
            return DocumentProcessor.process_docx(file_path)
        elif extension == '.txt':
            return DocumentProcessor.process_txt(file_path)
        else:
            # Return empty for unsupported file types
            return ""