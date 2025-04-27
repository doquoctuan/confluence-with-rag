import requests
import base64
import os
from typing import List, Dict, Any

class ConfluenceConnector:
    def __init__(self, base_url: str, username: str, api_token: str):
        self.base_url = base_url
        self.auth = base64.b64encode(f"{username}:{api_token}".encode()).decode()
        self.headers = {
            "Authorization": f"Basic {self.auth}",
            "Content-Type": "application/json"
        }
    
    def get_spaces(self) -> List[Dict[str, Any]]:
        """Get all spaces from Confluence"""
        url = f"{self.base_url}/rest/api/space"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()["results"]
    
    def get_pages_in_space(self, space_key: str) -> List[Dict[str, Any]]:
        """Get all pages in a space"""
        url = f"{self.base_url}/rest/api/space/{space_key}/content"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()["page"]["results"]
    
    def get_page_content(self, page_id: str) -> Dict[str, Any]:
        """Get the content of a specific page"""
        url = f"{self.base_url}/rest/api/content/{page_id}?expand=body.storage,version.when"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_page_attachments(self, page_id: str) -> List[Dict[str, Any]]:
        """Get all attachments of a specific page"""
        url = f"{self.base_url}/rest/api/content/{page_id}/child/attachment"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()["results"]
    
    def download_attachment(self, attachment_id, attachment_title, attachment_download_url: str, download_path: str) -> str:
        """Download a specific attachment"""
        url = f"{self.base_url}/{attachment_download_url}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        
        # Create download directory if it doesn't exist
        os.makedirs(download_path, exist_ok=True)
        
        file_path = os.path.join(download_path, response.headers.get('filename', f"{attachment_id}_{attachment_title}"))
        with open(file_path, 'wb') as f:
            f.write(response.content)
        
        return file_path