#!/usr/bin/env python3
"""
Simple YouTube URL test 
"""
import requests
import json

def test_simple_youtube():
    """Test with a simple YouTube URL"""
    
    # Try a different approach - test with video info first
    api_url = "http://127.0.0.1:8080/video-info"
    
    test_url = "https://www.youtube.com/watch?v=jNQXAC9IVRw"  # Me at the zoo - first YouTube video
    
    print("🧪 Testing YouTube video info extraction...")
    print(f"📺 YouTube URL: {test_url}")
    
    try:
        response = requests.post(api_url, json={"url": test_url}, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Video info extracted successfully!")
            print(f"📋 Title: {result.get('title', 'Unknown')}")
            print(f"🎯 Status: {result.get('status')}")
            
            formats = result.get('formats', {})
            print(f"📊 Available formats: {len(formats)}")
            for format_id, format_info in list(formats.items())[:3]:  # Show first 3
                print(f"  - {format_id}: {format_info.get('description')}")
                
        else:
            print(f"❌ Video info request failed: HTTP {response.status_code}")
            print(f"📄 Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_simple_youtube()