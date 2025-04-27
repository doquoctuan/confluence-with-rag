from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class Chunk:
    text: str
    metadata: Dict[str, Any]

class DocumentChunker:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def chunk_document(self, text: str, metadata: Dict[str, Any]) -> List[Chunk]:
        """Split text into overlapping chunks"""
        chunks = []
        
        if len(text) <= self.chunk_size:
            chunks.append(Chunk(text=text, metadata=metadata))
            return chunks
        
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            if end > len(text):
                end = len(text)
            
            # Find a good splitting point (at a period or paragraph)
            if end < len(text):
                # Try to find a period followed by space
                period_pos = text.rfind('. ', start, end)
                if period_pos > start + self.chunk_size // 2:
                    end = period_pos + 1  # Include the period
            
            chunk_text = text[start:end].strip()
            if chunk_text:
                # Add chunk index to metadata
                chunk_metadata = metadata.copy()
                chunk_metadata['chunk_index'] = len(chunks)
                chunks.append(Chunk(text=chunk_text, metadata=chunk_metadata))
            
            # Move start position for the next chunk, considering overlap
            start = end - self.chunk_overlap
            if start < 0:
                start = 0
        
        return chunks