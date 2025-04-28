import google.generativeai as genai
import os
from typing import List, Dict, Any, AsyncGenerator
import asyncio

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
            context = "\n\n".join([f"Document {doc['metadata'].get('title', 'Untitled')}:\n{doc['text']}" for i, doc in enumerate(context_documents)])
            
            prompt = f"""
            Based on the following information from Confluence documents, please answer the query:
            
            Query: {query}
            
            Context Information:
            {context}
            
            Please provide a comprehensive answer based on the information above. If the information doesn't contain the answer, please state that clearly.
            """
                    
        response = self.model.generate_content(prompt)
        return response.text
    
    async def generate_response_stream(self, query: str, context_documents: List[Dict[str, Any]] = None) -> AsyncGenerator[str, None]:
        """Generate a streaming response based on the query and retrieved documents"""
        if not context_documents:
            # No context documents provided, call LLM directly
            prompt = f"""
            Please answer the following query:
            
            Query: {query}
            
            Please provide a comprehensive answer. If you don't know the answer, please state that clearly.
            """
        else:
            # Format context from retrieved documents
            context = "\n\n".join([f"Document {doc['metadata'].get('title', 'Untitled')}:\n{doc['text']}" for i, doc in enumerate(context_documents)])
            
            prompt = f"""
            Based on the following information from Confluence documents, please answer the query:
            
            Query: {query}
            
            Context Information:
            {context}
            
            Please provide a comprehensive answer based on the information above. If the information doesn't contain the answer, please state that clearly.
            """
        
        # Use streaming generation
        response = self.model.generate_content(prompt, stream=True)
        
        # Process the streaming response
        chunk_buffer = ""
        async for chunk in self._iter_response(response):
            if chunk.text:
                chunk_buffer += chunk.text
                # You can adjust how granular the streaming is by changing the buffer size
                # For now, yield each piece as it comes
                yield chunk.text
    
    async def _iter_response(self, response):
        """Helper method to convert synchronous response iteration to async"""
        for chunk in response:
            yield chunk
            # Small delay to avoid blocking the event loop
            await asyncio.sleep(0.001)