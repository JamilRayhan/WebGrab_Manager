#!/usr/bin/env python3
"""
Browser Extension Auto-Installer for IDM
This script automatically installs the IDM extension in Chrome/Brave browsers
"""
import os
import sys
import json
import shutil
import subprocess
import platform
from pathlib import Path

class BrowserExtensionInstaller:
    def __init__(self):
        self.extension_dir = Path(__file__).parent / "browser_extension"
        self.temp_extension_id = "idm-download-manager"
        
    def get_browser_paths(self):
        """Get browser extension directories for different operating systems"""
        system = platform.system().lower()
        home = Path.home()
        
        paths = {
            'chrome': [],
            'brave': [],
            'chromium': []
        }
        
        if system == 'linux':
            paths['chrome'] = [
                home / '.config/google-chrome/Default/Extensions',
                home / '.config/google-chrome/Profile*/Extensions'
            ]
            paths['brave'] = [
                home / '.config/BraveSoftware/Brave-Browser/Default/Extensions',
                home / '.config/BraveSoftware/Brave-Browser/Profile*/Extensions'
            ]
            paths['chromium'] = [
                home / '.config/chromium/Default/Extensions',
                home / '.config/chromium/Profile*/Extensions'
            ]
        elif system == 'darwin':  # macOS
            paths['chrome'] = [
                home / 'Library/Application Support/Google/Chrome/Default/Extensions',
                home / 'Library/Application Support/Google/Chrome/Profile*/Extensions'
            ]
            paths['brave'] = [
                home / 'Library/Application Support/BraveSoftware/Brave-Browser/Default/Extensions',
                home / 'Library/Application Support/BraveSoftware/Brave-Browser/Profile*/Extensions'
            ]
        elif system == 'windows':
            paths['chrome'] = [
                home / 'AppData/Local/Google/Chrome/User Data/Default/Extensions',
                home / 'AppData/Local/Google/Chrome/User Data/Profile*/Extensions'
            ]
            paths['brave'] = [
                home / 'AppData/Local/BraveSoftware/Brave-Browser/User Data/Default/Extensions',
                home / 'AppData/Local/BraveSoftware/Brave-Browser/User Data/Profile*/Extensions'
            ]
        
        return paths
    
    def is_browser_running(self, browser_name):
        """Check if a browser is currently running"""
        try:
            if platform.system().lower() == 'linux':
                result = subprocess.run(['pgrep', '-f', browser_name], 
                                      capture_output=True, text=True)
                return len(result.stdout.strip()) > 0
            elif platform.system().lower() == 'darwin':
                result = subprocess.run(['pgrep', browser_name], 
                                      capture_output=True, text=True)
                return len(result.stdout.strip()) > 0
            elif platform.system().lower() == 'windows':
                result = subprocess.run(['tasklist', '/FI', f'IMAGENAME eq {browser_name}.exe'],
                                      capture_output=True, text=True)
                return browser_name in result.stdout
        except:
            pass
        return False
    
    def open_browser_extension_page(self, browser_name):
        """Open browser extension management page"""
        extension_urls = {
            'chrome': 'chrome://extensions/',
            'brave': 'brave://extensions/',
            'chromium': 'chrome://extensions/'
        }
        
        url = extension_urls.get(browser_name, 'chrome://extensions/')
        
        try:
            if platform.system().lower() == 'linux':
                # Try to open in existing browser window
                if browser_name == 'brave':
                    subprocess.run(['brave-browser', '--new-tab', url], check=False)
                elif browser_name == 'chrome':
                    subprocess.run(['google-chrome', '--new-tab', url], check=False)
                elif browser_name == 'chromium':
                    subprocess.run(['chromium-browser', '--new-tab', url], check=False)
            elif platform.system().lower() == 'darwin':
                subprocess.run(['open', '-a', browser_name.title(), url], check=False)
            elif platform.system().lower() == 'windows':
                subprocess.run(['start', '', url], shell=True, check=False)
        except Exception as e:
            print(f"Could not open browser: {e}")
    
    def create_developer_mode_instructions(self):
        """Create instructions for manual installation"""
        instructions = f"""
🚀 IDM Browser Extension Installation

To complete the extension installation:

1. Open your browser (Chrome/Brave/Chromium)
2. Go to Extensions page:
   - Chrome: chrome://extensions/
   - Brave: brave://extensions/
   - Chromium: chrome://extensions/

3. Enable "Developer mode" (toggle in top-right corner)

4. Click "Load unpacked" button

5. Select this folder: {self.extension_dir.absolute()}

6. The IDM Download Manager extension should now be installed!

Features:
- Right-click any link → "Download with IDM"
- YouTube videos get download buttons automatically
- Browser downloads are redirected to IDM
- Extension popup shows download status

Extension folder: {self.extension_dir.absolute()}
"""
        return instructions
    
    def install_extension(self):
        """Install the extension"""
        print("🔧 IDM Browser Extension Installer")
        print("=" * 50)
        
        # Check if extension directory exists
        if not self.extension_dir.exists():
            print("❌ Extension directory not found!")
            return False
        
        # Validate manifest
        manifest_path = self.extension_dir / "manifest.json"
        if not manifest_path.exists():
            print("❌ Extension manifest not found!")
            return False
        
        print(f"📁 Extension directory: {self.extension_dir}")
        
        # Check for running browsers
        browsers = ['chrome', 'brave', 'chromium']
        running_browsers = []
        
        for browser in browsers:
            if self.is_browser_running(browser):
                running_browsers.append(browser)
        
        if running_browsers:
            print(f"🌐 Detected running browsers: {', '.join(running_browsers)}")
            
            # Open extension page in the first detected browser
            browser_to_use = running_browsers[0]
            print(f"🚀 Opening extension page in {browser_to_use}...")
            self.open_browser_extension_page(browser_to_use)
            
        else:
            print("🔍 No browsers currently running")
            print("🚀 Starting browser with extension page...")
            
            # Try to start a browser
            if shutil.which('brave-browser'):
                subprocess.run(['brave-browser', 'brave://extensions/'], check=False)
            elif shutil.which('google-chrome'):
                subprocess.run(['google-chrome', 'chrome://extensions/'], check=False)
            elif shutil.which('chromium-browser'):
                subprocess.run(['chromium-browser', 'chrome://extensions/'], check=False)
            else:
                print("⚠️  No supported browser found")
        
        # Display instructions
        print("\n" + "=" * 50)
        print(self.create_developer_mode_instructions())
        
        return True
    
    def create_desktop_shortcut(self):
        """Create desktop shortcut for easy access"""
        if platform.system().lower() == 'linux':
            desktop_path = Path.home() / 'Desktop'
            if desktop_path.exists():
                shortcut_content = f"""[Desktop Entry]
Version=1.0
Name=IDM Extension Installer
Comment=Install IDM Browser Extension
Exec=python3 "{Path(__file__).absolute()}"
Icon={self.extension_dir / 'icons/icon48.png'}
Terminal=true
Type=Application
Categories=Utility;Network;
"""
                shortcut_path = desktop_path / 'idm-extension-installer.desktop'
                with open(shortcut_path, 'w') as f:
                    f.write(shortcut_content)
                
                # Make executable
                os.chmod(shortcut_path, 0o755)
                print(f"📱 Desktop shortcut created: {shortcut_path}")

def main():
    installer = BrowserExtensionInstaller()
    
    try:
        success = installer.install_extension()
        if success:
            installer.create_desktop_shortcut()
            print("\n✅ Extension installation process initiated!")
            print("💡 The extension will capture downloads and add YouTube download buttons")
            print("🔗 Make sure IDM is running for the extension to work properly")
        else:
            print("\n❌ Extension installation failed")
            return 1
            
    except KeyboardInterrupt:
        print("\n⏹️  Installation cancelled by user")
        return 1
    except Exception as e:
        print(f"\n❌ Error during installation: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
