"""
Download Worker Interface and Implementation
Follows Single Responsibility Principle - only handles the actual downloading
"""
from abc import ABC, abstractmethod
import threading
import requests
import os
import tempfile
import time
from typing import List, Tuple, Callable, Optional
from models import DownloadInfo, DownloadStatus
from progress_tracker import IProgressTracker

class IDownloadWorker(ABC):
    """Interface for download execution"""
    
    @abstractmethod
    def start_download(self, download_info: DownloadInfo, 
                      paused_event: threading.Event,
                      cancelled_event: threading.Event) -> bool:
        """Execute the download"""
        pass

class MultiPartDownloadWorker(IDownloadWorker):
    """Multi-part download worker implementation"""
    
    def __init__(self, progress_tracker: IProgressTracker):
        self.progress_tracker = progress_tracker
    
    def start_download(self, download_info: DownloadInfo, 
                      paused_event: threading.Event,
                      cancelled_event: threading.Event) -> bool:
        """Execute multi-part download"""
        try:
            return self._execute_multipart_download(
                download_info, paused_event, cancelled_event
            )
        except Exception as e:
            download_info.error_message = str(e)
            download_info.status = DownloadStatus.ERROR
            return False
    
    def _execute_multipart_download(self, download_info: DownloadInfo,
                                   paused_event: threading.Event,
                                   cancelled_event: threading.Event) -> bool:
        """Execute the actual multi-part download"""
        url = download_info.url
        save_path = download_info.save_path
        parts = download_info.parts
        file_size = download_info.file_size
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        
        # Calculate part sizes
        part_size = file_size // parts
        temp_files = []
        downloaded_bytes = [0] * parts
        start_time = time.time()
        
        def download_part(part_index: int, start_byte: int, end_byte: int):
            """Download a single part of the file"""
            try:
                headers = {
                    'Range': f'bytes={start_byte}-{end_byte}',
                    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
                }
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=f'_part_{part_index}')
                temp_files.append((part_index, temp_file.name))
                
                with requests.get(url, headers=headers, stream=True) as response:
                    response.raise_for_status()
                    
                    for chunk in response.iter_content(chunk_size=8192):
                        if cancelled_event.is_set():
                            break
                        
                        # Wait if paused
                        while not paused_event.is_set():
                            if cancelled_event.is_set():
                                break
                            time.sleep(0.1)
                        
                        if cancelled_event.is_set():
                            break
                        
                        temp_file.write(chunk)
                        downloaded_bytes[part_index] += len(chunk)
                        
                        # Update progress
                        self._update_progress(download_info, downloaded_bytes, file_size, start_time)
                
                temp_file.close()
                
            except Exception as e:
                print(f"Error in part {part_index}: {e}")
                download_info.error_message = str(e)
        
        # Start download threads
        threads = []
        for i in range(parts):
            start_byte = i * part_size
            end_byte = file_size - 1 if i == parts - 1 else (start_byte + part_size - 1)
            
            thread = threading.Thread(target=download_part, args=(i, start_byte, end_byte))
            threads.append(thread)
            thread.start()
        
        # Wait for all parts to complete
        for thread in threads:
            thread.join()
        
        # Handle completion or cancellation
        if cancelled_event.is_set():
            self._cleanup_temp_files(temp_files)
            download_info.status = DownloadStatus.CANCELLED
            return False
        else:
            success = self._merge_parts(temp_files, save_path)
            if success:
                download_info.status = DownloadStatus.COMPLETED
                download_info.progress = 100.0
                from datetime import datetime
                download_info.completed_at = datetime.now().isoformat()
                return True
            else:
                download_info.status = DownloadStatus.ERROR
                download_info.error_message = "Failed to merge parts"
                return False
    
    def _update_progress(self, download_info: DownloadInfo, downloaded_bytes: List[int],
                        file_size: int, start_time: float):
        """Update download progress information"""
        total_downloaded = sum(downloaded_bytes)
        progress = (total_downloaded / file_size) * 100 if file_size > 0 else 0
        elapsed_time = time.time() - start_time
        speed = total_downloaded / elapsed_time if elapsed_time > 0 else 0
        
        download_info.downloaded = total_downloaded
        download_info.progress = progress
        download_info.speed = speed
        
        # Estimate time remaining
        if speed > 0 and total_downloaded < file_size:
            download_info.estimated_time = (file_size - total_downloaded) / speed
        else:
            download_info.estimated_time = 0.0
        
        # Update via progress tracker
        self.progress_tracker.update_progress(download_info.id, progress, speed)
    
    def _cleanup_temp_files(self, temp_files: List[Tuple[int, str]]):
        """Clean up temporary files"""
        for _, temp_file_path in temp_files:
            if os.path.exists(temp_file_path):
                try:
                    os.unlink(temp_file_path)
                except:
                    pass  # Ignore cleanup errors
    
    def _merge_parts(self, temp_files: List[Tuple[int, str]], output_path: str) -> bool:
        """Merge downloaded parts into final file"""
        try:
            # Sort by part index
            temp_files.sort(key=lambda x: x[0])
            
            with open(output_path, 'wb') as output_file:
                for _, temp_file_path in temp_files:
                    with open(temp_file_path, 'rb') as temp_file:
                        output_file.write(temp_file.read())
                    os.unlink(temp_file_path)
            
            return True
        except Exception as e:
            print(f"Error merging parts: {e}")
            self._cleanup_temp_files(temp_files)
            return False

class SinglePartDownloadWorker(IDownloadWorker):
    """Single-part download worker for simpler downloads"""
    
    def __init__(self, progress_tracker: IProgressTracker):
        self.progress_tracker = progress_tracker
    
    def start_download(self, download_info: DownloadInfo,
                      paused_event: threading.Event,
                      cancelled_event: threading.Event) -> bool:
        """Execute single-part download"""
        try:
            url = download_info.url
            save_path = download_info.save_path
            
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            
            start_time = time.time()
            downloaded_bytes = 0
            
            with requests.get(url, stream=True) as response:
                response.raise_for_status()
                file_size = int(response.headers.get('content-length', 0))
                download_info.file_size = file_size
                
                with open(save_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if cancelled_event.is_set():
                            break
                        
                        # Wait if paused
                        while not paused_event.is_set():
                            if cancelled_event.is_set():
                                break
                            time.sleep(0.1)
                        
                        if cancelled_event.is_set():
                            break
                        
                        f.write(chunk)
                        downloaded_bytes += len(chunk)
                        
                        # Update progress
                        progress = (downloaded_bytes / file_size) * 100 if file_size > 0 else 0
                        elapsed_time = time.time() - start_time
                        speed = downloaded_bytes / elapsed_time if elapsed_time > 0 else 0
                        
                        download_info.downloaded = downloaded_bytes
                        download_info.progress = progress
                        download_info.speed = speed
                        
                        if speed > 0 and downloaded_bytes < file_size:
                            download_info.estimated_time = (file_size - downloaded_bytes) / speed
                        
                        self.progress_tracker.update_progress(download_info.id, progress, speed)
            
            if cancelled_event.is_set():
                download_info.status = DownloadStatus.CANCELLED
                if os.path.exists(save_path):
                    os.unlink(save_path)
                return False
            else:
                download_info.status = DownloadStatus.COMPLETED
                download_info.progress = 100.0
                from datetime import datetime
                download_info.completed_at = datetime.now().isoformat()
                return True
                
        except Exception as e:
            download_info.error_message = str(e)
            download_info.status = DownloadStatus.ERROR
            return False
