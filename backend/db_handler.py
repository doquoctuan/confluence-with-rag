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
                
                documents = [
                    {
                        'id': row[0],
                        'text': row[1],
                        'metadata': row[2],
                        'distance': row[3]
                    }
                    for row in results
                ]
                
                if documents and len(documents) > 0:
                    # Get the most similar document (first in the list)
                    base_document = documents[0]
                    # Get the full document by combining all related chunks
                    complete_document = self.get_complete_document(base_document)
                    return [complete_document]
                
                return documents
    
    def get_complete_document(self, base_doc: Dict[str, Any]) -> Dict[str, Any]:
        """Retrieve all chunks belonging to the same document and combine them"""
        try:
            metadata = base_doc['metadata']
            if isinstance(metadata, str):
                metadata = json.loads(metadata)
            
            # Extract document identifiers
            doc_identifiers = {}
            for key in ['space_key', 'title', 'source']:
                if key in metadata:
                    doc_identifiers[key] = metadata[key]
            
            if not doc_identifiers:
                return base_doc
                
            # Get all chunks of the same document
            all_chunks = self.get_document_chunks(doc_identifiers)
            
            # If no additional chunks were found, return the original
            if not all_chunks or len(all_chunks) <= 1:
                return base_doc
                
            # Combine all chunks into a complete document
            combined_text = self.combine_chunks(all_chunks)
            
            # Return a document with the combined text
            result = base_doc.copy()
            result['text'] = combined_text
            result['is_complete_document'] = True
            result['chunk_count'] = len(all_chunks)
            
            return result
        except Exception as e:
            print(f"Error getting complete document: {str(e)}")
            return base_doc
    
    def get_document_chunks(self, doc_identifiers: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get all chunks belonging to the same document"""
        query_conditions = []
        query_params = []
        
        for key, value in doc_identifiers.items():
            query_conditions.append(f"metadata->>'%s' = %%s")
            query_params.append(key)
            query_params.append(value)
        
        if not query_conditions:
            return []
            
        query_where = " AND ".join(query_conditions)
        query_where = query_where.replace("%s", "{}").format(*(["%s"] * len(doc_identifiers)))
        
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                query = f"""
                SELECT id, text, metadata, created_at
                FROM documents
                WHERE {query_where}
                ORDER BY metadata->>'chunk_index' ASC NULLS LAST
                """
                
                cur.execute(query, query_params[1::2])  # Skip the keys, only use values
                results = cur.fetchall()
                
                return [
                    {
                        'id': row[0],
                        'text': row[1],
                        'metadata': row[2] if isinstance(row[2], dict) else json.loads(row[2]),
                        'created_at': row[3]
                    }
                    for row in results
                ]
    
    def combine_chunks(self, chunks: List[Dict[str, Any]]) -> str:
        """Combine multiple chunks into a single document"""
        # Sort chunks by their index if available
        sorted_chunks = sorted(
            chunks, 
            key=lambda x: int(x['metadata'].get('chunk_index', 0)) 
                if isinstance(x['metadata'], dict) 
                else int(json.loads(x['metadata']).get('chunk_index', 0))
        )
        
        # Combine the text of all chunks
        return "\n\n".join(chunk['text'] for chunk in sorted_chunks)