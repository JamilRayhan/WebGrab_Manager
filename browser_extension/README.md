# IDM Browser Extension

Advanced browser extension that integrates Chrome/Brave/Chromium browsers with the IDM Download Manager.

## Structure

- `background.js` - Main service worker for download interception
- `manifest.json` - Chrome extension manifest (v3)
- `popup.html`, `popup.js`, `popup-styles.css` - Extension popup UI
- `youtube-integration.js` - YouTube video download support
- `styles.css` - Shared styles
- `create_extension_icons.py` - Script to generate icons
- `icons/` - Extension icons
- `docs/` - Extension documentation
- `src/` - SOLID-compliant source code
  - `interfaces/` - Service interfaces (SOLID)
  - `services/` - Service implementations
  - `utils/` - Utility modules

## Documentation
- `docs/AUTOMATIC_DOWNLOAD_GUIDE.md` - How automatic interception works
- `docs/SOLID_ANALYSIS.md` - SOLID review of extension code

## Contributing
See main project `CONTRIBUTING.md` for guidelines.

## Features

### 🎯 **Universal Download Capture**
- **Context Menus**: Right-click any link, image, video, or audio → "Download with IDM"
- **Download Interception**: All browser downloads are automatically redirected to IDM
- **Smart Detection**: Automatically detects downloadable content on pages

### 🎬 **YouTube Integration**
- **Download Buttons**: Automatic download buttons on YouTube videos
- **Multiple Formats**: Video (MP4/WebM), Audio (MP3/WAV), Subtitles (SRT)
- **Quality Selection**: Choose from available quality options
- **Background Processing**: Downloads handled by IDM with multi-part acceleration

### 📱 **Extension Popup**
- **Quick Download**: Add URLs directly from the extension
- **Current Tab Actions**: Download current page or find media
- **Recent Downloads**: View and manage active downloads
- **Connection Status**: Real-time IDM connection monitoring

### 🔧 **Smart Features**
- **Auto-Installation**: Installs automatically when IDM starts
- **Connection Monitoring**: Visual indicators for IDM connection status
- **Error Handling**: Graceful fallbacks when IDM is not available
- **Notifications**: Desktop notifications for download status

## Installation

### Automatic Installation
1. Start IDM Download Manager
2. Extension installer opens automatically
3. Follow the browser instructions

### Manual Installation
1. Open Chrome/Brave/Chromium
2. Navigate to `chrome://extensions/` (or `brave://extensions/`)
3. Enable "Developer mode" (top-right toggle)
4. Click "Load unpacked"
5. Select the `browser_extension` folder
6. Extension should appear in your browser toolbar

## Usage

### Download Any Link
1. Right-click any download link
2. Select "Download with IDM"
3. Download starts automatically in IDM

### YouTube Downloads
1. Visit any YouTube video
2. Look for the "📥 IDM Download" button below the video
3. Click to see format options
4. Choose your preferred format

### Extension Popup
1. Click the IDM extension icon in toolbar
2. Use quick download for any URL
3. View recent downloads and status
4. Access IDM management functions

## File Structure

```
browser_extension/
├── manifest.json           # Extension configuration
├── background.js           # Service worker (main logic)
├── popup.html             # Extension popup interface
├── popup.js               # Popup functionality
├── popup-styles.css       # Popup styling
├── youtube-integration.js  # YouTube-specific features
├── styles.css             # YouTube integration styles
└── icons/                 # Extension icons
    ├── icon16.png
    ├── icon48.png
    └── icon128.png
```

## API Integration

The extension communicates with IDM through REST API:

### Endpoints Used
- `POST /download` - Add new download
- `GET /downloads` - Get current downloads
- `GET /history` - Get download history
- `POST /download/<id>/start|pause|resume|cancel` - Control downloads

### Data Format
```json
{
  "url": "https://example.com/file.zip",
  "save_path": "~/Downloads/file.zip",
  "parts": 6,
  "youtube": false,
  "format": "video"
}
```

## Browser Compatibility

### Supported Browsers
- ✅ **Google Chrome** (v88+)
- ✅ **Brave Browser** (v1.20+)
- ✅ **Chromium** (v88+)
- ✅ **Microsoft Edge** (Chromium-based)

### Required Permissions
- `contextMenus` - Right-click download options
- `activeTab` - Access current tab information
- `notifications` - Show download notifications
- `downloads` - Intercept browser downloads
- `storage` - Store extension settings
- `scripting` - Inject YouTube integration
- `<all_urls>` - Access any website for downloads

## YouTube Download Formats

### Video Formats
- **MP4**: Best compatibility, smaller file size
- **WebM**: Open format, good quality
- **Various Qualities**: 360p, 720p, 1080p, 4K (when available)

### Audio Formats
- **MP3**: Universal compatibility
- **WAV**: High quality, larger file size
- **M4A**: Good quality, smaller size

### Additional Options
- **Subtitles**: Download SRT subtitle files
- **Thumbnails**: Save video thumbnails
- **Metadata**: Preserve video information

## Troubleshooting

### Extension Not Working
1. **Check IDM**: Make sure IDM is running (http://127.0.0.1:8080)
2. **Refresh Extension**: Disable and re-enable the extension
3. **Restart Browser**: Close and reopen your browser
4. **Check Permissions**: Ensure all required permissions are granted

### YouTube Integration Issues
1. **Reload Page**: Refresh the YouTube page
2. **Check Console**: Open browser dev tools for errors
3. **Clear Cache**: Clear browser cache and cookies
4. **Update Extension**: Reinstall with latest version

### Download Problems
1. **IDM Connection**: Verify IDM server is running
2. **Firewall**: Check if firewall blocks port 8080
3. **URL Validation**: Ensure download URLs are valid
4. **Disk Space**: Check available storage space

## Development

### Building the Extension
```bash
cd browser_extension/
python create_extension_icons.py  # Generate icons
```

### Testing
1. Load extension in developer mode
2. Check console for errors
3. Test on various websites
4. Verify IDM integration

### Contributing
1. Fork the repository
2. Create feature branch
3. Test thoroughly
4. Submit pull request

## Security & Privacy

### Data Handling
- **No Data Collection**: Extension doesn't collect personal data
- **Local Processing**: All operations performed locally
- **Secure Communication**: HTTPS when possible
- **Permission Minimal**: Only requests necessary permissions

### Network Access
- **IDM Communication**: Local API calls to 127.0.0.1:8080
- **Download URLs**: Only processes user-initiated downloads
- **No Tracking**: No analytics or tracking services

## License

This extension is part of the IDM Download Manager project and follows the same license terms.

## Support

For support and bug reports:
1. Check the troubleshooting section
2. Review console logs for errors
3. Ensure IDM is running and updated
4. Report issues with detailed information

---

**🚀 Enjoy faster downloads with IDM Browser Extension!**
