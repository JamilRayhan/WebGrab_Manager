"""
Download Storage Interface and Implementation
Follows Single Responsibility Principle - only handles data persistence
"""
from abc import ABC, abstractmethod
import json
import os
from typing import List, Dict, Optional
from dataclasses import asdict
from models import DownloadInfo, DownloadStatus

class IDownloadStorage(ABC):
    """Interface for download data persistence"""
    
    @abstractmethod
    def save_downloads(self, downloads: Dict[str, DownloadInfo]) -> bool:
        """Save downloads to storage"""
        pass
    
    @abstractmethod
    def load_downloads(self) -> Dict[str, DownloadInfo]:
        """Load downloads from storage"""
        pass
    
    @abstractmethod
    def clear_storage(self) -> bool:
        """Clear all stored data"""
        pass

class JSONDownloadStorage(IDownloadStorage):
    """JSON file implementation of download storage"""
    
    def __init__(self, storage_path: str = None):
        self._storage_path = storage_path or os.path.expanduser('~/.idm_history.json')
    
    def save_downloads(self, downloads: Dict[str, DownloadInfo]) -> bool:
        """Save downloads to JSON file"""
        try:
            history_data = []
            for download in downloads.values():
                download_dict = asdict(download)
                download_dict['status'] = download.status.value
                history_data.append(download_dict)
            
            with open(self._storage_path, 'w') as f:
                json.dump(history_data, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving downloads: {e}")
            return False
    
    def load_downloads(self) -> Dict[str, DownloadInfo]:
        """Load downloads from JSON file"""
        downloads = {}
        try:
            if os.path.exists(self._storage_path):
                with open(self._storage_path, 'r') as f:
                    history_data = json.load(f)
                
                for item in history_data:
                    item['status'] = DownloadStatus(item['status'])
                    download_info = DownloadInfo(**item)
                    downloads[download_info.id] = download_info
        except Exception as e:
            print(f"Error loading downloads: {e}")
        
        return downloads
    
    def clear_storage(self) -> bool:
        """Clear the JSON storage file"""
        try:
            if os.path.exists(self._storage_path):
                os.remove(self._storage_path)
            return True
        except Exception as e:
            print(f"Error clearing storage: {e}")
            return False
