#!/usr/bin/env python3
"""
Test script for YouTube download functionality
"""
import requests
import json
import time

def test_youtube_download():
    """Test YouTube download via API"""
    
    # IDM API endpoint
    api_url = "http://127.0.0.1:8080/download"
    
    # Test YouTube URL (short public domain video for testing)
    test_url = "https://www.youtube.com/watch?v=tZ8ehplVFp4"  # Rick Roll (short video)
    
    # Test data
    download_data = {
        "url": test_url,
        "save_path": "~/Downloads/test_youtube_video.mp4",
        "parts": 1,
        "youtube": True,
        "format": "best[height<=480][ext=mp4]/best[height<=480]"
    }
    
    print("🧪 Testing YouTube download functionality...")
    print(f"📺 YouTube URL: {test_url}")
    print(f"💾 Save path: {download_data['save_path']}")
    print(f"🎬 Format: {download_data['format']}")
    print()
    
    try:
        # Send download request
        print("📡 Sending download request...")
        response = requests.post(api_url, json=download_data, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Download request successful!")
            print(f"📋 Download ID: {result.get('download_id')}")
            print(f"🎯 Status: {result.get('status')}")
            print()
            
            # Check download status
            downloads_url = "http://127.0.0.1:8080/downloads"
            print("📊 Checking download status...")
            
            for i in range(5):  # Check 5 times
                time.sleep(2)
                status_response = requests.get(downloads_url)
                if status_response.status_code == 200:
                    downloads = status_response.json().get('downloads', [])
                    for download in downloads:
                        if download['id'] == result.get('download_id'):
                            print(f"📈 Status: {download['status']}, Progress: {download.get('progress', 0):.1f}%")
                            break
                else:
                    print("❌ Failed to get download status")
                    
        else:
            print(f"❌ Download request failed: HTTP {response.status_code}")
            print(f"📄 Response: {response.text}")
            
    except requests.RequestException as e:
        print(f"❌ Network error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    test_youtube_download()