from sentence_transformers import SentenceTransformer

class EmbeddingGenerator:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        # Load model
        self.model = SentenceTransformer(model_name)
    
    def generate_embedding(self, text: str) -> list:
        """Generate embeddings for the given text"""
        # Generate embedding
        embedding = self.model.encode(text)
        return embedding.tolist()