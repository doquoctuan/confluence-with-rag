import psycopg2
import json
from psycopg2.extras import execute_values
from typing import List, Dict, Any
import os

class PostgresVectorDB:
    def __init__(self):
        self.connection_params = {}
        self.init_db()
    
    def get_connection(self):
        """Get a connection to the database"""
        self.connection_params = {
            "host": os.getenv("DB_HOST"),
            "port": int(os.getenv("DB_PORT", 5432)),
            "dbname": os.getenv("DB_NAME"),
            "user": os.getenv("DB_USER"),
            "password": os.getenv("DB_PASSWORD")
        }
        return psycopg2.connect(**self.connection_params)
    
    def init_db(self):
        """Initialize the database with required tables and extensions"""
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                # Enable pgvector extension
                cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
                
                # Create documents table
                cur.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id SERIAL PRIMARY KEY,
                    text TEXT NOT NULL,
                    embedding vector(384),
                    metadata JSONB NOT NULL,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                );
                """)
                
                # Create index for fast vector search
                cur.execute("""
                CREATE INDEX IF NOT EXISTS documents_embedding_idx ON documents
                USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
                """)
            conn.commit()
    
    def store_document(self, text: str, embedding: List[float], metadata: Dict[str, Any]):
        """Store a document with its embedding and metadata"""
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO documents (text, embedding, metadata)
                    VALUES (%s, %s, %s)
                    """,
                    (text, embedding, json.dumps(metadata))
                )
            conn.commit()
    
    def store_documents_batch(self, documents: List[Dict[str, Any]]):
        """Store multiple documents in batch"""
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                values = [
                    (doc['text'], doc['embedding'], json.dumps(doc['metadata']))
                    for doc in documents
                ]
                execute_values(
                    cur,
                    """
                    INSERT INTO documents (text, embedding, metadata)
                    VALUES %s
                    """,
                    values,
                    template="(%s, %s, %s)"
                )
            conn.commit()
    
    def search_similar(self, query_embedding: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        """Search for similar documents based on embedding similarity"""
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, text, metadata, embedding <=> %s::vector AS distance
                    FROM documents
                    WHERE embedding <=> %s::vector <= 0.35
                    ORDER BY distance ASC
                    LIMIT %s
                    """,
                    (query_embedding, query_embedding, limit)
                )
                results = cur.fetchall()
                
                return [
                    {
                        'id': row[0],
                        'text': row[1],
                        'metadata': row[2],
                        'distance': row[3]
                    }
                    for row in results
                ]