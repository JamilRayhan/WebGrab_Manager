"""
SOLID-compliant Download Manager Implementation
"""
from abc import ABC, abstractmethod
import threading
import requests
import os
import time
from datetime import datetime
from typing import List, Dict, Optional

# Import shared models
from models import DownloadStatus, DownloadInfo

# Import our SOLID-compliant components
from storage_interface import IDownloadStorage, JSONDownloadStorage
from progress_tracker import IProgressTracker, QtProgressTracker
from download_worker import IDownloadWorker, MultiPartDownloadWorker

class IDownloadManager(ABC):
    """Main interface for download management operations"""
    
    @abstractmethod
    def add_download(self, url: str, save_path: str, parts: int) -> str:
        """Add a new download and return its ID"""
        pass
    
    @abstractmethod
    def start_download(self, download_id: str) -> bool:
        """Start a download by ID"""
        pass
    
    @abstractmethod
    def pause_download(self, download_id: str) -> bool:
        """Pause a download by ID"""
        pass
    
    @abstractmethod
    def resume_download(self, download_id: str) -> bool:
        """Resume a download by ID"""
        pass
    
    @abstractmethod
    def cancel_download(self, download_id: str) -> bool:
        """Cancel a download by ID"""
        pass
    
    @abstractmethod
    def get_downloads(self) -> List[DownloadInfo]:
        """Get all downloads"""
        pass
    
    @abstractmethod
    def get_download_history(self) -> List[DownloadInfo]:
        """Get download history"""
        pass

class IDownloadRepository(ABC):
    """Interface for download data management"""
    
    @abstractmethod
    def add_download(self, download_info: DownloadInfo) -> bool:
        """Add download to repository"""
        pass
    
    @abstractmethod
    def get_download(self, download_id: str) -> Optional[DownloadInfo]:
        """Get download by ID"""
        pass
    
    @abstractmethod
    def update_download(self, download_info: DownloadInfo) -> bool:
        """Update download information"""
        pass
    
    @abstractmethod
    def remove_download(self, download_id: str) -> bool:
        """Remove download from repository"""
        pass
    
    @abstractmethod
    def get_all_downloads(self) -> List[DownloadInfo]:
        """Get all downloads"""
        pass

class InMemoryDownloadRepository(IDownloadRepository):
    """In-memory implementation of download repository"""
    
    def __init__(self, storage: IDownloadStorage):
        self._downloads: Dict[str, DownloadInfo] = {}
        self._storage = storage
        self._load_from_storage()
    
    def _load_from_storage(self):
        """Load downloads from persistent storage"""
        self._downloads = self._storage.load_downloads()
    
    def _save_to_storage(self):
        """Save downloads to persistent storage"""
        return self._storage.save_downloads(self._downloads)
    
    def add_download(self, download_info: DownloadInfo) -> bool:
        """Add download to repository"""
        self._downloads[download_info.id] = download_info
        return self._save_to_storage()
    
    def get_download(self, download_id: str) -> Optional[DownloadInfo]:
        """Get download by ID"""
        return self._downloads.get(download_id)
    
    def update_download(self, download_info: DownloadInfo) -> bool:
        """Update download information"""
        if download_info.id in self._downloads:
            self._downloads[download_info.id] = download_info
            return self._save_to_storage()
        return False
    
    def remove_download(self, download_id: str) -> bool:
        """Remove download from repository"""
        if download_id in self._downloads:
            del self._downloads[download_id]
            return self._save_to_storage()
        return False
    
    def get_all_downloads(self) -> List[DownloadInfo]:
        """Get all downloads"""
        return list(self._downloads.values())

class DownloadExecutor:
    """Handles the execution of downloads using worker pattern"""
    
    def __init__(self, worker: IDownloadWorker, progress_tracker: IProgressTracker):
        self.worker = worker
        self.progress_tracker = progress_tracker
        self._active_downloads: Dict[str, Dict] = {}  # Store control events
    
    def execute_download(self, download_info: DownloadInfo) -> bool:
        """Execute a download asynchronously"""
        if download_info.id in self._active_downloads:
            return False  # Already active
        
        # Create control events
        paused_event = threading.Event()
        cancelled_event = threading.Event()
        paused_event.set()  # Start in resumed state
        
        self._active_downloads[download_info.id] = {
            'paused': paused_event,
            'cancelled': cancelled_event,
            'thread': None
        }
        
        # Start progress tracking
        self.progress_tracker.start_tracking(download_info.id)
        
        # Start download in separate thread
        download_thread = threading.Thread(
            target=self._download_worker_wrapper,
            args=(download_info, paused_event, cancelled_event)
        )
        download_thread.daemon = True
        self._active_downloads[download_info.id]['thread'] = download_thread
        download_thread.start()
        
        return True
    
    def _download_worker_wrapper(self, download_info: DownloadInfo,
                                paused_event: threading.Event,
                                cancelled_event: threading.Event):
        """Wrapper for download worker with cleanup"""
        try:
            download_info.status = DownloadStatus.DOWNLOADING
            self.progress_tracker.update_status(download_info.id, download_info.status.value)
            
            success = self.worker.start_download(download_info, paused_event, cancelled_event)
            
        except Exception as e:
            download_info.error_message = str(e)
            download_info.status = DownloadStatus.ERROR
        finally:
            # Cleanup
            if download_info.id in self._active_downloads:
                del self._active_downloads[download_info.id]
            
            self.progress_tracker.update_status(download_info.id, download_info.status.value)
            self.progress_tracker.stop_tracking(download_info.id)
    
    def pause_download(self, download_id: str) -> bool:
        """Pause a download"""
        if download_id in self._active_downloads:
            self._active_downloads[download_id]['paused'].clear()
            return True
        return False
    
    def resume_download(self, download_id: str) -> bool:
        """Resume a download"""
        if download_id in self._active_downloads:
            self._active_downloads[download_id]['paused'].set()
            return True
        return False
    
    def cancel_download(self, download_id: str) -> bool:
        """Cancel a download"""
        if download_id in self._active_downloads:
            self._active_downloads[download_id]['cancelled'].set()
            return True
        return False
    
    def is_download_active(self, download_id: str) -> bool:
        """Check if download is currently active"""
        return download_id in self._active_downloads

class DownloadManager(IDownloadManager):
    """
    Main Download Manager following SOLID principles:
    - Single Responsibility: Coordinates download operations
    - Open/Closed: Extensible through dependency injection
    - Liskov Substitution: Implements interface properly
    - Interface Segregation: Uses focused interfaces
    - Dependency Inversion: Depends on abstractions
    """
    
    def __init__(self, 
                 repository: IDownloadRepository = None,
                 progress_tracker: IProgressTracker = None,
                 download_worker: IDownloadWorker = None):
        # Dependency injection with sensible defaults
        self._repository = repository or InMemoryDownloadRepository(JSONDownloadStorage())
        self._progress_tracker = progress_tracker or QtProgressTracker()
        self._executor = DownloadExecutor(
            download_worker or MultiPartDownloadWorker(self._progress_tracker),
            self._progress_tracker
        )
        self._download_counter = self._get_max_counter()
    
    def _get_max_counter(self) -> int:
        """Get the maximum counter from existing downloads"""
        downloads = self._repository.get_all_downloads()
        if not downloads:
            return 0
        return max([int(d.id.split('_')[1]) for d in downloads], default=0)
    
    def _generate_download_id(self) -> str:
        """Generate unique download ID"""
        self._download_counter += 1
        return f"download_{self._download_counter}_{int(time.time())}"
    
    def _get_file_info(self, url: str, save_path: str) -> tuple:
        """Get file information from URL"""
        try:
            response = requests.head(url, allow_redirects=True, timeout=10)
            file_size = int(response.headers.get('content-length', 0))
            filename = os.path.basename(save_path) or os.path.basename(url.split('?')[0])
            return file_size, filename
        except Exception:
            return 0, os.path.basename(save_path) or "unknown_file"
    
    # Expose progress tracker signals for UI
    @property
    def progress_tracker(self) -> IProgressTracker:
        """Get the progress tracker for connecting signals"""
        return self._progress_tracker
    
    def add_download(self, url: str, save_path: str, parts: int) -> str:
        """Add a new download to the queue"""
        try:
            # Get file info
            file_size, filename = self._get_file_info(url, save_path)
            
            download_id = self._generate_download_id()
            download_info = DownloadInfo(
                id=download_id,
                url=url,
                save_path=save_path,
                filename=filename,
                parts=parts,
                file_size=file_size,
                downloaded=0,
                status=DownloadStatus.QUEUED,
                created_at=datetime.now().isoformat()
            )
            
            if self._repository.add_download(download_info):
                self._progress_tracker.update_status(download_id, download_info.status.value)
                return download_id
            return ""
            
        except Exception as e:
            print(f"Error adding download: {e}")
            return ""
    
    def start_download(self, download_id: str) -> bool:
        """Start a specific download"""
        download_info = self._repository.get_download(download_id)
        if not download_info:
            return False
        
        if download_info.status == DownloadStatus.DOWNLOADING:
            return True  # Already downloading
        
        if self._executor.is_download_active(download_id):
            return True  # Already active
        
        # Update status to downloading
        download_info.status = DownloadStatus.DOWNLOADING
        self._repository.update_download(download_info)
        
        return self._executor.execute_download(download_info)
    
    def pause_download(self, download_id: str) -> bool:
        """Pause a specific download"""
        download_info = self._repository.get_download(download_id)
        if not download_info:
            return False
        
        if self._executor.pause_download(download_id):
            download_info.status = DownloadStatus.PAUSED
            self._repository.update_download(download_info)
            self._progress_tracker.update_status(download_id, download_info.status.value)
            return True
        return False
    
    def resume_download(self, download_id: str) -> bool:
        """Resume a specific download"""
        download_info = self._repository.get_download(download_id)
        if not download_info:
            return False
        
        if self._executor.resume_download(download_id):
            download_info.status = DownloadStatus.DOWNLOADING
            self._repository.update_download(download_info)
            self._progress_tracker.update_status(download_id, download_info.status.value)
            return True
        return False
    
    def cancel_download(self, download_id: str) -> bool:
        """Cancel a specific download"""
        download_info = self._repository.get_download(download_id)
        if not download_info:
            return False
        
        if self._executor.cancel_download(download_id):
            download_info.status = DownloadStatus.CANCELLED
            self._repository.update_download(download_info)
            self._progress_tracker.update_status(download_id, download_info.status.value)
            return True
        return False
    
    def get_downloads(self) -> List[DownloadInfo]:
        """Get all downloads (active and completed)"""
        return self._repository.get_all_downloads()
    
    def get_download_history(self) -> List[DownloadInfo]:
        """Get download history sorted by creation date"""
        downloads = self._repository.get_all_downloads()
        return sorted(downloads, key=lambda x: x.created_at, reverse=True)
    
    def get_download_by_id(self, download_id: str) -> Optional[DownloadInfo]:
        """Get specific download by ID"""
        return self._repository.get_download(download_id)
    
    def remove_download(self, download_id: str) -> bool:
        """Remove download from history"""
        # Cancel if still downloading
        if self._executor.is_download_active(download_id):
            self.cancel_download(download_id)
        
        return self._repository.remove_download(download_id)
    
    def clear_history(self) -> bool:
        """Clear all download history"""
        # Cancel all active downloads first
        for download in self.get_downloads():
            if self._executor.is_download_active(download.id):
                self.cancel_download(download.id)
        
        # Clear repository
        downloads = self._repository.get_all_downloads()
        for download in downloads:
            self._repository.remove_download(download.id)
        
        return True
