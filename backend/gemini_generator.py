import google.generativeai as genai
import os
from typing import List, Dict, Any

class GeminiGenerator:
    def __init__(self, api_key: str = None):
        if api_key:
            self.api_key = api_key
        else:
            self.api_key = os.environ.get("GEMINI_API_KEY")
        
        if not self.api_key:
            raise ValueError("Gemini API key is required")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')
    
    def generate_response(self, query: str, context_documents: List[Dict[str, Any]] = None) -> str:
        """Generate a response based on the query and retrieved documents"""
        if not context_documents:
            # No context documents provided, call LLM directly
            prompt = f"""
            Please answer the following query:
            
            Query: {query}
            
            Please provide a comprehensive answer. If you don't know the answer, please state that clearly.
            """
        else:
            # Format context from retrieved documents
            context = "\n\n".join([f"Document {doc["metadata"].get("title", "Untitled")}:\n{doc['text']}" for i, doc in enumerate(context_documents)])
            
            prompt = f"""
            Based on the following information from Confluence documents, please answer the query:
            
            Query: {query}
            
            Context Information:
            {context}
            
            Please provide a comprehensive answer based on the information above. If the information doesn't contain the answer, please state that clearly.
            """
                    
        response = self.model.generate_content(prompt)
        return response.text