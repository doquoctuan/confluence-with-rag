import os
from typing import Optional
from confluence_connector import ConfluenceConnector
from document_processor import DocumentProcessor
from document_chunker import DocumentChunker
from embedding_generator import EmbeddingGenerator
from db_handler import PostgresVectorDB
import json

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
        total_spaces = len(spaces)
        print(f"Starting ingestion of all {total_spaces} Confluence spaces...")
        
        for i, space in enumerate(spaces, 1):
            space_key = space['key']
            space_name = space.get('name', 'Unknown')
            print(f"\n[{i}/{total_spaces}] Processing space: {space_name} (Key: {space_key})")
            self.ingest_space(space_key)
            
        print(f"\nCompleted ingestion of all {total_spaces} Confluence spaces.")
    
    def ingest_space(self, space_key: str):
        """Ingest a specific space"""
        pages = self.confluence.get_pages_in_space(space_key)
        total_pages = len(pages)
        print(f"Ingesting space '{space_key}' with {total_pages} pages...")
        
        for i, page in enumerate(pages, 1):
            print(f"[{i}/{total_pages}] Processing page: {page.get('title', 'Unknown title')} (ID: {page['id']})")
            self.ingest_page(page['id'])
            
        print(f"Completed ingestion of space '{space_key}' - {total_pages} pages processed.")
    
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
                    'url': self.confluence.base_url.rstrip('/') + processed_page['url'],
                    'last_modified': processed_page['last_modified']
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
        #     attachment_title = attachment['title']
        #     attachment_download_url = attachment['_links']['download']
        #     file_path = self.confluence.download_attachment(
        #         attachment_id, 
        #         attachment_title, 
        #         attachment_download_url, 
        #         self.download_path + "/" + page_id)
            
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
        #                 'file_path': file_path,
        #                 'url': self.confluence.base_url.rstrip('/') + attachment_download_url,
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
    
    def ingest_from_json(self, json_path: str, space_filter: Optional[str] = None):
        """
        Ingest data from a JSON file containing Confluence exported data
        
        Args:
            json_path: Path to the JSON file
            space_filter: If provided, only ingest pages from this space
        """
        # Check if file exists
        if not os.path.exists(json_path):
            raise FileNotFoundError(f"JSON file not found at: {json_path}")
        
        # Load JSON data
        print(f"Loading data from {json_path}...")
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Count total pages to process
        if space_filter:
            filtered_data = [item for item in data if item.get('SPACEKEY') == space_filter]
            total_pages = len(filtered_data)
            print(f"Found {total_pages} pages in space {space_filter}")
        else:
            total_pages = len(data)
            print(f"Found {total_pages} pages in JSON file")
        
        # Process each page in the JSON data
        for idx, page in enumerate(data):
            # Skip if space filter is provided and doesn't match
            if space_filter and page.get('SPACEKEY') != space_filter:
                continue
            
            # Extract page data
            title = page.get('TITLE', 'Untitled')
            space_key = page.get('SPACEKEY', 'Unknown')
            
            # Simple progress indication
            progress = (idx + 1) / total_pages * 100
            print(f"Processing page {idx+1}/{total_pages} ({progress:.1f}%): {title} in space {space_key}")
            
            # Process the document (chunk and store in the database)
            processed_page = DocumentProcessor.process_json_document(page)

            if processed_page:
                # Chunk the page content
                chunks = self.chunker.chunk_document(
                    processed_page['content'], 
                    metadata={
                        'space_key': processed_page['space_key'],
                        'title': processed_page['title'],
                        'source': processed_page['source']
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

        print(f"Completed processing {total_pages} pages from JSON file")
        
