#!/usr/bin/env python3
"""
Test YouTube download with better error handling
"""
import requests
import json
import time

def test_youtube_download_detailed():
    """Test YouTube download with detailed error checking"""
    
    api_url = "http://127.0.0.1:8080/download"
    downloads_url = "http://127.0.0.1:8080/downloads"
    
    # Use a simple, known working YouTube URL
    test_url = "https://www.youtube.com/watch?v=jNQXAC9IVRw"  # Me at the zoo - first YouTube video
    
    download_data = {
        "url": test_url,
        "save_path": "~/Downloads/test_youtube_simple.mp4", 
        "parts": 1,
        "youtube": True,
        "format": "worst"  # Use worst quality for faster download
    }
    
    print("🧪 Testing YouTube download with detailed logging...")
    print(f"📺 YouTube URL: {test_url}")
    print(f"💾 Save path: {download_data['save_path']}")
    print(f"🎬 Format: {download_data['format']}")
    print()
    
    try:
        print("📡 Sending download request...")
        response = requests.post(api_url, json=download_data, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Download request successful!")
            print(f"📋 Download ID: {result.get('download_id')}")
            print(f"🎯 Status: {result.get('status')}")
            
            download_id = result.get('download_id')
            
            # Check status more frequently and get detailed info
            print("\n📊 Monitoring download progress...")
            for i in range(10):  # Check 10 times
                time.sleep(3)  # Wait 3 seconds between checks
                
                try:
                    status_response = requests.get(downloads_url, timeout=5)
                    if status_response.status_code == 200:
                        downloads = status_response.json().get('downloads', [])
                        
                        target_download = None
                        for download in downloads:
                            if download['id'] == download_id:
                                target_download = download
                                break
                        
                        if target_download:
                            status = target_download['status']
                            progress = target_download.get('progress', 0)
                            error_msg = target_download.get('error_message', 'None')
                            
                            print(f"📈 Check {i+1}: Status={status}, Progress={progress:.1f}%, Error={error_msg}")
                            
                            if status == 'completed':
                                print("🎉 Download completed successfully!")
                                break
                            elif status == 'error':
                                print(f"❌ Download failed with error: {error_msg}")
                                break
                        else:
                            print("❓ Download not found in list")
                    else:
                        print("❌ Failed to get download status")
                        
                except Exception as e:
                    print(f"❌ Status check error: {e}")
                    
        else:
            print(f"❌ Download request failed: HTTP {response.status_code}")
            try:
                error_response = response.json()
                print(f"📄 Error: {error_response}")
            except:
                print(f"📄 Response: {response.text}")
            
    except requests.RequestException as e:
        print(f"❌ Network error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    test_youtube_download_detailed()