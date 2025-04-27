from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from dotenv import load_dotenv
from typing import List
import os

from embedding_generator import EmbeddingGenerator
from db_handler import PostgresVectorDB
from gemini_generator import GeminiGenerator

# Load environment variables
load_dotenv()

app = FastAPI(title="Confluence RAG API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request and response models
class SearchQuery(BaseModel):
    query: str

class SourceDocument(BaseModel):
    title: str
    url: str
    snippet: str
    similarity: float

class SearchResponse(BaseModel):
    query: str
    answer: str
    sources: List[SourceDocument]

# Initialize components
embedding_gen = EmbeddingGenerator()
db = PostgresVectorDB()
generator = GeminiGenerator(api_key=os.getenv("GEMINI_API_KEY"))

@app.post("/api/search", response_model=SearchResponse)
async def search_endpoint(query: SearchQuery):
    try:
        # Generate embedding for the query
        query_embedding = embedding_gen.generate_embedding(query.query)
        
        # Search for similar documents
        similar_docs = db.search_similar(query_embedding, limit=5)
        
        # Generate response using Gemini
        answer = generator.generate_response(query.query, similar_docs)
        
        # Prepare result with source documents
        sources = [
            SourceDocument(
                title=doc["metadata"].get("title", "Untitled"),
                url=doc["metadata"].get("url", ""),
                snippet=doc["text"][:200] + "..." if len(doc["text"]) > 200 else doc["text"],
                similarity=1 - doc["distance"]  # Convert distance to similarity score
            )
            for doc in similar_docs
        ]
        
        return SearchResponse(
            query=query.query,
            answer=answer,
            sources=sources
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing search: {str(e)}")
    
@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
