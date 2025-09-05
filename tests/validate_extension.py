#!/usr/bin/env python3
"""
IDM Extension Validation Script
Tests automatic download interception functionality
"""

import requests
import json
import time
import subprocess
import os
from urllib.parse import urlparse

class IDMExtensionValidator:
    def __init__(self):
        self.idm_server = "http://127.0.0.1:8080"
        self.test_urls = [
            "https://httpbin.org/json",
            "https://jsonplaceholder.typicode.com/posts",
            "https://httpbin.org/image/png",
            "https://via.placeholder.com/500x500/0000FF/808080?Text=IDM_Test"
        ]
    
    def test_server_connectivity(self):
        """Test if IDM server is running and accessible"""
        print("🔍 Testing IDM Server Connectivity...")
        try:
            response = requests.post(
                f"{self.idm_server}/download",
                json={"url": "https://httpbin.org/json", "filename": "connectivity_test.json"},
                timeout=5
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Server responsive: {data.get('status', 'unknown')}")
                return True
            else:
                print(f"❌ Server returned status: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Server connection failed: {e}")
            return False
    
    def test_download_endpoint(self):
        """Test various download scenarios"""
        print("\n🧪 Testing Download Endpoints...")
        
        for i, url in enumerate(self.test_urls, 1):
            print(f"\n--- Test {i}: {url} ---")
            try:
                parsed_url = urlparse(url)
                filename = f"test_{i}_{parsed_url.path.split('/')[-1] or 'download'}"
                
                response = requests.post(
                    f"{self.idm_server}/download",
                    json={"url": url, "filename": filename},
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"✅ Download initiated: {data.get('download_id')}")
                    print(f"   Parts: {data.get('parts', 'N/A')}")
                    print(f"   Save path: {data.get('save_path', 'N/A')}")
                else:
                    print(f"❌ Download failed: {response.status_code}")
                    print(f"   Response: {response.text}")
            
            except Exception as e:
                print(f"❌ Error testing {url}: {e}")
            
            time.sleep(1)  # Brief pause between tests
    
    def check_extension_files(self):
        """Verify extension files are in place"""
        print("\n📁 Checking Extension Files...")
        
        extension_dir = "browser_extension"
        required_files = [
            "manifest.json",
            "background.js",
            "popup.html",
            "popup.js",
            "src/services/DownloadService.js",
            "src/services/NotificationService.js",
            "src/utils/ConfigManager.js",
            "src/utils/UrlUtils.js"
        ]
        
        all_present = True
        for file_path in required_files:
            full_path = os.path.join(extension_dir, file_path)
            if os.path.exists(full_path):
                print(f"✅ {file_path}")
            else:
                print(f"❌ Missing: {file_path}")
                all_present = False
        
        return all_present
    
    def validate_manifest_permissions(self):
        """Check if manifest.json has required permissions"""
        print("\n🔐 Validating Manifest Permissions...")
        
        try:
            with open("browser_extension/manifest.json", 'r') as f:
                manifest = json.load(f)
            
            required_permissions = [
                "downloads", "webRequest", "webRequestBlocking", 
                "notifications", "storage", "contextMenus"
            ]
            
            actual_permissions = manifest.get("permissions", [])
            
            all_present = True
            for perm in required_permissions:
                if perm in actual_permissions:
                    print(f"✅ Permission: {perm}")
                else:
                    print(f"❌ Missing permission: {perm}")
                    all_present = False
            
            # Check host permissions
            host_permissions = manifest.get("host_permissions", [])
            if "<all_urls>" in host_permissions:
                print("✅ Host permissions: <all_urls>")
            else:
                print("❌ Missing <all_urls> host permission")
                all_present = False
            
            return all_present
        
        except Exception as e:
            print(f"❌ Error reading manifest: {e}")
            return False
    
    def generate_test_report(self):
        """Generate a comprehensive test report"""
        print("\n" + "="*60)
        print("🎯 IDM EXTENSION VALIDATION REPORT")
        print("="*60)
        
        # Test server
        server_ok = self.test_server_connectivity()
        
        # Test endpoints
        self.test_download_endpoint()
        
        # Check files
        files_ok = self.check_extension_files()
        
        # Check permissions
        permissions_ok = self.validate_manifest_permissions()
        
        print("\n" + "="*60)
        print("📊 VALIDATION SUMMARY")
        print("="*60)
        
        print(f"IDM Server:           {'✅ PASS' if server_ok else '❌ FAIL'}")
        print(f"Extension Files:      {'✅ PASS' if files_ok else '❌ FAIL'}")
        print(f"Manifest Permissions: {'✅ PASS' if permissions_ok else '❌ FAIL'}")
        
        overall_status = server_ok and files_ok and permissions_ok
        print(f"\nOverall Status:       {'🎉 READY FOR TESTING' if overall_status else '🔧 NEEDS ATTENTION'}")
        
        if overall_status:
            print("\n🚀 NEXT STEPS:")
            print("1. Load extension in Chrome (chrome://extensions/)")
            print("2. Open test_downloads.html in browser")
            print("3. Click download links to test automatic interception")
            print("4. Verify downloads are sent to IDM instead of browser")
        else:
            print("\n🔧 ISSUES TO RESOLVE:")
            if not server_ok:
                print("- Start IDM server: python src/main.py")
            if not files_ok:
                print("- Ensure all extension files are present")
            if not permissions_ok:
                print("- Update manifest.json permissions")
        
        return overall_status

def main():
    print("🧪 IDM Extension Validation Starting...")
    validator = IDMExtensionValidator()
    validator.generate_test_report()

if __name__ == "__main__":
    main()
