# 🚀 IDM Browser Extension - Automatic Download Interception

## Overview
The IDM Browser Extension now features **automatic download interception** that seamlessly captures download requests and sends them to the IDM Download Manager without any manual intervention.

## 🎯 Key Features

### ✅ Automatic Download Capture
- **Multi-Layer Interception**: Downloads are intercepted at multiple points:
  - `onDeterminingFilename`: Early interception before download starts
  - `onCreated`: Standard interception when download is created
  - `webRequest`: Monitor web requests for downloadable content

### ✅ Smart Download Detection
- Automatically detects downloadable file types (.zip, .exe, .pdf, .mp4, etc.)
- Monitors Content-Disposition headers
- Recognizes direct file downloads
- Handles both direct links and programmatic downloads

### ✅ Seamless Integration
- No manual URL copying required
- Background processing with notifications
- Automatic IDM server communication
- Fallback to browser download if IDM is unavailable

## 🔧 Installation & Setup

### 1. Install Browser Extension
```bash
# From the IDM project root
python install_browser_extension.py
```

### 2. Load Extension in Chrome
1. Open Chrome and go to `chrome://extensions/`
2. Enable "Developer mode" (top right)
3. Click "Load unpacked"
4. Select the `browser_extension` folder
5. Verify the extension appears with proper permissions

### 3. Start IDM Server
```bash
# From the IDM project root
python src/main.py
```

## 🎮 How It Works

### Automatic Download Flow
1. **User clicks download link** or download starts automatically
2. **Extension intercepts** the download request immediately
3. **Smart detection** determines if it's a downloadable file
4. **IDM integration** sends request to local IDM server
5. **Download management** handles the file with multi-part downloading
6. **Notification** informs user of successful interception

### Manual Override Options
- **Context Menu**: Right-click any link → "Download with IDM"
- **Popup Interface**: Click extension icon to manually add URLs
- **YouTube Integration**: Automatic video download detection

## 🧪 Testing the Extension

### Test Page
Open the included test page: `test_downloads.html`
- Contains various download types (PDF, images, archives, media)
- Tests automatic interception functionality
- Provides troubleshooting guidance

### Expected Behavior
✅ **Downloads intercepted automatically**
✅ **Notifications appear**: "Download intercepted by IDM"
✅ **Files sent to IDM server**
✅ **Progress tracking in IDM GUI**
❌ **No manual URL copying needed**

## 🔍 Troubleshooting

### Extension Not Intercepting Downloads
1. **Check Permissions**: Ensure all permissions are granted in `chrome://extensions/`
2. **Verify Server**: Make sure IDM server is running on `http://127.0.0.1:8080`
3. **Console Check**: Open Developer Tools → Console for error messages
4. **Reload Extension**: Disable and re-enable the extension

### Downloads Still Going to Browser
1. **File Type**: Some files may not be recognized as downloadable
2. **HTTPS Issues**: Mixed content may cause interception failures
3. **Server Down**: Extension falls back to browser if IDM server unavailable

### Permission Issues
Ensure these permissions are granted:
- `downloads` - Required for download interception
- `webRequest` - Needed for request monitoring
- `webRequestBlocking` - Allows request modification
- `<all_urls>` - Enables interception on all websites

## 🎯 Advanced Configuration

### Custom File Types
Edit `src/utils/UrlUtils.js` to add more downloadable extensions:
```javascript
static isDownloadableUrl(url) {
    const downloadableExtensions = ['.zip', '.exe', '.pdf', '.mp4', '.avi', 
                                  '.mkv', '.mp3', '.wav', '.doc', '.docx', 
                                  '.ppt', '.pptx', '.xls', '.xlsx', '.dmg',
                                  '.deb', '.rpm', '.tar.gz', '.rar', '.7z'];
    // Add your custom extensions here
}
```

### Server Configuration
Modify `src/idm_server.py` for custom server settings:
- Change port from default 8080
- Add authentication
- Configure download paths
- Adjust chunk sizes

## 📊 Architecture Overview

### SOLID Implementation
The extension follows SOLID principles with:
- **Single Responsibility**: Each service handles one concern
- **Open/Closed**: Easy to extend with new download sources
- **Liskov Substitution**: Interface-based design
- **Interface Segregation**: Small, focused interfaces
- **Dependency Inversion**: Services depend on abstractions

### Service Layer
```
DownloadService     → Handles download interception and processing
NotificationService → Manages user notifications
ConfigManager       → Configuration and settings management
UrlUtils           → URL validation and processing utilities
```

## 🚀 Usage Examples

### Automatic Downloads
Simply click any download link on any website:
```html
<a href="https://example.com/file.zip" download>Download File</a>
```
The extension automatically intercepts and sends to IDM.

### Context Menu
Right-click any link:
```
Right-click → "Download with IDM"
```

### YouTube Integration
Visit any YouTube video page:
- Extension automatically detects video URLs
- Provides download options in context menu
- Integrates with yt-dlp for video extraction

## 🔒 Security & Privacy

### Data Handling
- **Local Processing**: All downloads processed locally
- **No External Services**: Direct browser-to-IDM communication
- **Privacy Focused**: No data sent to third parties

### Permissions Justified
- `downloads`: Required for intercepting browser downloads
- `webRequest`: Needed to monitor network requests
- `storage`: Saves user preferences and configuration
- `notifications`: Provides download status updates

## 🎉 Success Indicators

When working correctly, you should see:
1. **Immediate Interception**: Downloads don't start in browser
2. **IDM Notifications**: "Download intercepted by IDM" messages
3. **IDM GUI Updates**: Downloads appear in main application
4. **No Manual Steps**: Zero user intervention required

---

**Note**: This extension transforms the manual download process into a seamless, automatic experience that rivals commercial download managers like Windows IDM.
