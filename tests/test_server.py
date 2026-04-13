#!/usr/bin/env python3
"""
Test server for YouTube downloads - no GUI
"""
import sys
import threading
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from download_manager import DownloadManager  
from progress_tracker import QtProgressTracker
from download_worker import MultiPartDownloadWorker
from idm_server import IDMServer

def main():
    """Run server only for testing"""
    print("🚀 Starting IDM Test Server...")
    
    # Create minimal progress tracker without Qt
    class SimpleProgressTracker:
        def update_progress(self, download_id, progress):
            print(f"Progress {download_id}: {progress}%")
        
        def update_status(self, download_id, status):
            print(f"Status {download_id}: {status}")
        
        def update_speed(self, download_id, speed):
            print(f"Speed {download_id}: {speed} KB/s")
    
    # Create download manager with simple tracker
    progress_tracker = SimpleProgressTracker()
    download_worker = MultiPartDownloadWorker(progress_tracker)
    
    download_manager = DownloadManager(
        repository=None,
        progress_tracker=progress_tracker,
        download_worker=download_worker
    )
    
    # Create and run server
    server = IDMServer(download_manager)
    print("📡 Server running on http://127.0.0.1:8080")
    print("📺 YouTube download support enabled")
    print("🧪 Ready for testing...")
    print("Press Ctrl+C to stop")
    
    try:
        server.run()
    except KeyboardInterrupt:
        print("\n🛑 Server stopped")

if __name__ == "__main__":
    main()