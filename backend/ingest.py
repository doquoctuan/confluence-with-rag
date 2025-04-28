import os
import argparse
from dotenv import load_dotenv
from data_ingestion import DataIngestion

# Load environment variables
load_dotenv()

def main():
    parser = argparse.ArgumentParser(description='Ingest Confluence content for RAG system')
    parser.add_argument('--base-url', help='Confluence base URL', default=os.getenv('CONFLUENCE_BASE_URL'))
    parser.add_argument('--username', help='Confluence username', default=os.getenv('CONFLUENCE_USERNAME'))
    parser.add_argument('--api-token', help='Confluence API token', default=os.getenv('CONFLUENCE_API_TOKEN'))
    parser.add_argument('--download-path', default='./backend/attachments', help='Path to download attachments')
    parser.add_argument('--space', help='Specific space key to ingest, omit to ingest all spaces')
    parser.add_argument('--page', help='Specific page ID to ingest')
    parser.add_argument('--chunk-size', type=int, default=200, help='Size of each document chunk')
    parser.add_argument('--chunk-overlap', type=int, default=0, help='Overlap between chunks')
    parser.add_argument('--from-json', default='./backend/data/confluence-exported-data.json', help='Path to a JSON file containing Confluence exported data')
    
    args = parser.parse_args()
    
    # Initialize ingestion
    ingestion = DataIngestion(
        confluence_base_url=args.base_url if not args.from_json else None,
        username=args.username if not args.from_json else None,
        api_token=args.api_token if not args.from_json else None,
        download_path=args.download_path,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap
    )
    
    # Run ingestion based on specified scope
    if args.from_json:
        print(f"Ingesting data from JSON file: {args.from_json}")
        ingestion.ingest_from_json(args.from_json, args.space)
    elif args.page:
        # Check if credentials are provided for API-based ingestion
        if not args.base_url or not args.username or not args.api_token:
            raise ValueError("Confluence credentials are required for API-based ingestion. Provide them as arguments or environment variables.")
        print(f"Ingesting page ID: {args.page}")
        ingestion.ingest_page(args.page)
    elif args.space:
        # Check if credentials are provided for API-based ingestion
        if not args.base_url or not args.username or not args.api_token:
            raise ValueError("Confluence credentials are required for API-based ingestion. Provide them as arguments or environment variables.")
        print(f"Ingesting space: {args.space}")
        ingestion.ingest_space(args.space)
    else:
        # Check if credentials are provided for API-based ingestion
        if not args.base_url or not args.username or not args.api_token:
            raise ValueError("Confluence credentials are required for API-based ingestion. Provide them as arguments or environment variables.")
        print("Ingesting all spaces")
        ingestion.ingest_all_spaces()
    
    print("Ingestion completed successfully")

if __name__ == "__main__":
    main()