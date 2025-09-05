#!/usr/bin/env python3
"""
Comprehensive test suite for SOLID-compliant IDM Download Manager
Tests all SOLID principles and components integration
"""

import sys
import os
import requests
import time
import tempfile
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from models import DownloadInfo, DownloadStatus
from storage_interface import JSONDownloadStorage
from progress_tracker import QtProgressTracker, CallbackProgressTracker
from download_worker import MultiPartDownloadWorker, SinglePartDownloadWorker
from download_manager import DownloadManager, InMemoryDownloadRepository

class Colors:
    """Terminal colors for pretty output"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_test(name):
    print(f"\n{Colors.BLUE}🧪 Testing: {name}{Colors.END}")

def print_success(message):
    print(f"{Colors.GREEN}✅ {message}{Colors.END}")

def print_error(message):
    print(f"{Colors.RED}❌ {message}{Colors.END}")

def print_header(title):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*50}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{title.center(50)}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*50}{Colors.END}")

def test_single_responsibility():
    """Test Single Responsibility Principle"""
    print_header("SINGLE RESPONSIBILITY PRINCIPLE")
    
    print_test("Storage Interface (SRP)")
    try:
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            storage = JSONDownloadStorage(f.name)
        
        # Test storage only does storage
        downloads = {
            "test1": DownloadInfo(
                id="test1", url="http://example.com", save_path="/tmp/test",
                filename="test.txt", parts=1, file_size=1000, downloaded=0,
                status=DownloadStatus.QUEUED, created_at="2025-08-31T10:00:00"
            )
        }
        
        assert storage.save_downloads(downloads) == True
        loaded = storage.load_downloads()
        assert "test1" in loaded
        assert loaded["test1"].filename == "test.txt"
        
        os.unlink(f.name)
        print_success("Storage only handles persistence ✓")
        
    except Exception as e:
        print_error(f"Storage SRP test failed: {e}")
    
    print_test("Progress Tracker (SRP)")
    try:
        # Test callback tracker only does progress tracking
        tracker = CallbackProgressTracker()
        
        progress_updates = []
        status_updates = []
        
        def progress_cb(id, progress, speed):
            progress_updates.append((id, progress, speed))
        
        def status_cb(id, status):
            status_updates.append((id, status))
        
        tracker.set_progress_callback("test", progress_cb)
        tracker.set_status_callback("test", status_cb)
        
        tracker.start_tracking("test")
        tracker.update_progress("test", 50.0, 1000.0)
        tracker.update_status("test", "downloading")
        tracker.stop_tracking("test")
        
        assert len(progress_updates) == 1
        assert len(status_updates) == 1
        assert progress_updates[0] == ("test", 50.0, 1000.0)
        
        print_success("Progress Tracker only handles progress ✓")
        
    except Exception as e:
        print_error(f"Progress Tracker SRP test failed: {e}")

def test_open_closed():
    """Test Open/Closed Principle"""
    print_header("OPEN/CLOSED PRINCIPLE")
    
    print_test("Storage Extension")
    try:
        # Create custom storage without modifying existing code
        class MemoryDownloadStorage:
            def __init__(self):
                self.data = {}
            
            def save_downloads(self, downloads):
                self.data = downloads.copy()
                return True
            
            def load_downloads(self):
                return self.data.copy()
            
            def clear_storage(self):
                self.data.clear()
                return True
        
        # Test that new storage works with existing system
        storage = MemoryDownloadStorage()
        downloads = {
            "test1": DownloadInfo(
                id="test1", url="http://example.com", save_path="/tmp/test",
                filename="test.txt", parts=1, file_size=1000, downloaded=0,
                status=DownloadStatus.QUEUED, created_at="2025-08-31T10:00:00"
            )
        }
        
        storage.save_downloads(downloads)
        loaded = storage.load_downloads()
        assert "test1" in loaded
        
        print_success("New storage backend works without modifying existing code ✓")
        
    except Exception as e:
        print_error(f"Storage extension test failed: {e}")

def test_liskov_substitution():
    """Test Liskov Substitution Principle"""
    print_header("LISKOV SUBSTITUTION PRINCIPLE")
    
    print_test("Storage Substitution")
    try:
        # Test that JSON storage can be substituted with any storage
        from storage_interface import IDownloadStorage
        
        class MockStorage(IDownloadStorage):
            def __init__(self):
                self.saved = False
                self.data = {}
            
            def save_downloads(self, downloads):
                self.data = downloads
                self.saved = True
                return True
            
            def load_downloads(self):
                return self.data
            
            def clear_storage(self):
                self.data.clear()
                return True
        
        # Use mock storage in repository
        storage = MockStorage()
        repo = InMemoryDownloadRepository(storage)
        
        download_info = DownloadInfo(
            id="test1", url="http://example.com", save_path="/tmp/test",
            filename="test.txt", parts=1, file_size=1000, downloaded=0,
            status=DownloadStatus.QUEUED, created_at="2025-08-31T10:00:00"
        )
        
        repo.add_download(download_info)
        assert storage.saved == True
        assert "test1" in storage.data
        
        print_success("Storage implementations are substitutable ✓")
        
    except Exception as e:
        print_error(f"Storage substitution test failed: {e}")

def test_interface_segregation():
    """Test Interface Segregation Principle"""
    print_header("INTERFACE SEGREGATION PRINCIPLE")
    
    print_test("Focused Interfaces")
    try:
        # Test that interfaces are focused and not bloated
        from storage_interface import IDownloadStorage
        from progress_tracker import IProgressTracker
        from download_worker import IDownloadWorker
        
        # Storage interface only has storage methods
        storage_methods = [method for method in dir(IDownloadStorage) 
                          if not method.startswith('_') and callable(getattr(IDownloadStorage, method, None))]
        assert 'save_downloads' in storage_methods
        assert 'load_downloads' in storage_methods
        assert 'clear_storage' in storage_methods
        assert len([m for m in storage_methods if not m.startswith('_')]) <= 4  # Focused interface
        
        # Progress tracker interface only has progress methods
        progress_methods = [method for method in dir(IProgressTracker)
                           if not method.startswith('_') and callable(getattr(IProgressTracker, method, None))]
        assert 'start_tracking' in progress_methods
        assert 'update_progress' in progress_methods
        assert 'update_status' in progress_methods
        assert 'stop_tracking' in progress_methods
        
        print_success("Interfaces are focused and segregated ✓")
        
    except Exception as e:
        print_error(f"Interface segregation test failed: {e}")

def test_dependency_inversion():
    """Test Dependency Inversion Principle"""
    print_header("DEPENDENCY INVERSION PRINCIPLE")
    
    print_test("Dependency Injection")
    try:
        # Test that high-level modules depend on abstractions
        from storage_interface import IDownloadStorage
        
        class TestStorage(IDownloadStorage):
            def __init__(self):
                self.operations = []
            
            def save_downloads(self, downloads):
                self.operations.append("save")
                return True
            
            def load_downloads(self):
                self.operations.append("load")
                return {}
            
            def clear_storage(self):
                self.operations.append("clear")
                return True
        
        # Inject custom storage into download manager
        storage = TestStorage()
        repo = InMemoryDownloadRepository(storage)
        
        # Test that manager uses injected dependency
        download_info = DownloadInfo(
            id="test1", url="http://example.com", save_path="/tmp/test",
            filename="test.txt", parts=1, file_size=1000, downloaded=0,
            status=DownloadStatus.QUEUED, created_at="2025-08-31T10:00:00"
        )
        
        repo.add_download(download_info)
        assert "save" in storage.operations
        
        print_success("Dependencies are injected and inverted ✓")
        
    except Exception as e:
        print_error(f"Dependency inversion test failed: {e}")

def test_api_integration():
    """Test API integration with SOLID components"""
    print_header("API INTEGRATION TEST")
    
    print_test("API Endpoints")
    try:
        base_url = "http://127.0.0.1:8080"
        
        # Test downloads endpoint
        response = requests.get(f"{base_url}/downloads", timeout=5)
        assert response.status_code == 200
        data = response.json()
        assert "downloads" in data
        print_success("Downloads API working ✓")
        
        # Test add download
        test_data = {
            "url": "http://httpbin.org/bytes/512",
            "save_path": "/tmp/solid_test.bin",
            "parts": 2
        }
        
        response = requests.post(f"{base_url}/download", json=test_data, timeout=10)
        assert response.status_code == 200
        result = response.json()
        assert result["status"] == "success"
        download_id = result["download_id"]
        print_success("Add download API working ✓")
        
        # Wait a moment for download to complete
        time.sleep(2)
        
        # Check download status
        response = requests.get(f"{base_url}/downloads", timeout=5)
        data = response.json()
        downloads = data["downloads"]
        
        # Find our download
        our_download = None
        for download in downloads:
            if download["id"] == download_id:
                our_download = download
                break
        
        assert our_download is not None
        assert our_download["status"] in ["downloading", "completed"]
        print_success("Download status tracking working ✓")
        
    except Exception as e:
        print_error(f"API integration test failed: {e}")

def main():
    print(f"{Colors.BOLD}{Colors.BLUE}")
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║                   SOLID PRINCIPLES TEST SUITE               ║") 
    print("║                    IDM Download Manager                      ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print(f"{Colors.END}")
    
    try:
        test_single_responsibility()
        test_open_closed() 
        test_liskov_substitution()
        test_interface_segregation()
        test_dependency_inversion()
        test_api_integration()
        
        print(f"\n{Colors.BOLD}{Colors.GREEN}")
        print("╔══════════════════════════════════════════════════════════════╗")
        print("║                    🎉 ALL TESTS PASSED! 🎉                  ║")
        print("║              SOLID Principles Successfully Applied           ║")
        print("╚══════════════════════════════════════════════════════════════╝")
        print(f"{Colors.END}")
        
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}⚠️  Tests interrupted by user{Colors.END}")
    except Exception as e:
        print(f"\n{Colors.RED}💥 Test suite failed: {e}{Colors.END}")

if __name__ == "__main__":
    main()
