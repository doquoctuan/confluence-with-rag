import os
from typing import List, Dict, Any
from confluence_connector import ConfluenceConnector
from document_processor import DocumentProcessor
from document_chunker import DocumentChunker
from embedding_generator import EmbeddingGenerator
from db_handler import PostgresVectorDB

class DataIngestion:
    def __init__(
        self, 
        confluence_base_url: str, 
        username: str, 
        api_token: str,
        download_path: str = "./attachments",
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ):
        self.confluence = ConfluenceConnector(confluence_base_url, username, api_token)
        self.download_path = download_path
        self.chunker = DocumentChunker(chunk_size, chunk_overlap)
        self.embedding_generator = EmbeddingGenerator()
        self.db = PostgresVectorDB()
        
        # Create download directory if it doesn't exist
        os.makedirs(download_path, exist_ok=True)
    
    def ingest_all_spaces(self):
        """Ingest all spaces from Confluence"""
        spaces = self.confluence.get_spaces()
        for space in spaces:
            self.ingest_space(space['key'])
    
    def ingest_space(self, space_key: str):
        """Ingest a specific space"""
        pages = self.confluence.get_pages_in_space(space_key)
        for page in pages:
            self.ingest_page(page['id'])
    
    def ingest_page(self, page_id: str):
        """Ingest a specific page and its attachments"""
        # Get page content
        page_data = self.confluence.get_page_content(page_id)
        processed_page = DocumentProcessor.process_confluence_page(page_data)
        
        if processed_page:
            # Chunk the page content
            chunks = self.chunker.chunk_document(
                processed_page['content'], 
                metadata={
                    'id': processed_page['id'],
                    'title': processed_page['title'],
                    'type': 'page',
                    'url': processed_page['url']
                }
            )
            
            # Generate embeddings and store in DB
            for chunk in chunks:
                embedding = self.embedding_generator.generate_embedding(chunk.text)
                self.db.store_document(
                    text=chunk.text,
                    embedding=embedding,
                    metadata=chunk.metadata
                )
        
        # Get and process attachments
        # attachments = self.confluence.get_page_attachments(page_id)
        # for attachment in attachments:
        #     attachment_id = attachment['id']
        #     file_path = self.confluence.download_attachment(attachment_id, self.download_path)
            
        #     # Process attachment content based on file type
        #     attachment_text = DocumentProcessor.process_attachment(file_path)
            
        #     if attachment_text:
        #         # Chunk the attachment content
        #         chunks = self.chunker.chunk_document(
        #             attachment_text,
        #             metadata={
        #                 'id': attachment_id,
        #                 'title': attachment['title'],
        #                 'type': 'attachment',
        #                 'page_id': page_id,
        #                 'file_path': file_path
        #             }
        #         )
                
        #         # Generate embeddings and store in DB
        #         for chunk in chunks:
        #             embedding = self.embedding_generator.generate_embedding(chunk.text)
        #             self.db.store_document(
        #                 text=chunk.text,
        #                 embedding=embedding,
        #                 metadata=chunk.metadata
        #             )