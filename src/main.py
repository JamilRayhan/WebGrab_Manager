import sys
import threading
import subprocess
from pathlib import Path
from PyQt5.QtWidgets import QApplication
from download_manager import DownloadManager
from progress_tracker import QtProgressTracker
from download_worker import MultiPartDownloadWorker
from idm_server import IDMServer
from idm_ui import IDMUI

def install_browser_extension():
    """Install browser extension automatically"""
    try:
        extension_installer = Path(__file__).parent.parent / "install_browser_extension.py"
        if extension_installer.exists():
            print("🔧 Installing browser extension...")
            # Run in background to avoid blocking the main application
            subprocess.run([sys.executable, str(extension_installer)], 
                         check=False, 
                         stdout=subprocess.DEVNULL, 
                         stderr=subprocess.DEVNULL)
    except Exception as e:
        print(f"Could not install browser extension: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Create SOLID-compliant download manager with dependency injection
    progress_tracker = QtProgressTracker()
    download_worker = MultiPartDownloadWorker(progress_tracker)
    
    download_manager = DownloadManager(
        repository=None,  # Will use default InMemoryDownloadRepository with JSONDownloadStorage
        progress_tracker=progress_tracker,
        download_worker=download_worker
    )
    
    # Create and start server in background thread
    server = IDMServer(download_manager)
    server_thread = threading.Thread(target=server.run, daemon=True)
    server_thread.start()
    
    # Install browser extension
    extension_thread = threading.Thread(target=install_browser_extension, daemon=True)
    extension_thread.start()
    
    print("🚀 IDM Download Manager starting...")
    print("📡 Server running on http://127.0.0.1:8080")
    print("🌐 Browser extension installing...")
    print("💻 GUI loading...")
    
    # Create and show UI
    ui = IDMUI(download_manager)
    ui.show()
    
    sys.exit(app.exec_())
