# Internet Download Manager (IDM) for Linux

An advanced, open-source Internet Download Manager for Linux, inspired by IDM for Windows. Features multi-part downloads, pause/resume, browser extension integration, and a SOLID-compliant architecture.

## Features

- Multi-part accelerated downloads
- Pause, resume, and queue management
- Download history and progress tracking
- Browser extension for automatic download interception
- YouTube video download support
- SOLID principles applied throughout codebase
- GUI built with PyQt5
- REST API for remote control

## Requirements

- Python 3.x
- PyQt5
- requests
- tqdm
- ffmpeg (system binary preferred; auto-provided via `imageio-ffmpeg` dependency in most environments)

See `requirements.txt` for full list.

## Installation

1. Clone the repository or navigate to the project directory.
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## Documentation

Project documentation is available in the [`docs/`](docs/) folder:
- [PROJECT_OVERVIEW.md](docs/PROJECT_OVERVIEW.md)
- [USAGE_GUIDE.md](docs/USAGE_GUIDE.md)
- [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [AUTOMATIC_DOWNLOAD_GUIDE.md](browser_extension/AUTOMATIC_DOWNLOAD_GUIDE.md)

## Usage

Run the application:
```
python src/main.py
```


See [USAGE_GUIDE.md](docs/USAGE_GUIDE.md) for full instructions.

## Browser Extension

The Chrome extension automatically intercepts downloads and sends them to IDM. See [AUTOMATIC_DOWNLOAD_GUIDE.md](browser_extension/AUTOMATIC_DOWNLOAD_GUIDE.md) for setup and usage.

## Tests

Unit tests are located in the [`tests/`](tests/) folder:
- `tests/test_download_manager.py`
- `tests/test_idm_server.py`

Run tests with:
```
python -m unittest discover tests
```

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

## Troubleshooting

### 403 Forbidden Errors
Some servers (like Microsoft downloads) may block requests with 403 Forbidden errors. This can happen due to:
- **Expired URLs**: Download links from Microsoft often have expiration times
- **Server restrictions**: Some servers block automated requests
- **Geographic restrictions**: Content may not be available in your region

**Solutions:**
1. Try downloading with **1 part** instead of multiple parts
2. Use a different download source if available
3. Check if the URL is still valid
4. Some Microsoft downloads require specific authentication

### Multi-part Download Issues
- If multi-part download fails, the application will automatically show an error
- Use 1 part for servers that don't support range requests
- Large files may take time to combine parts after download
 - Large files may take time to combine parts after download

## Contributing

See [CONTRIBUTING.md](docs/CONTRIBUTING.md) for guidelines.

## Browser Extension

The project includes a Chrome browser extension that allows you to send download links directly to IDM without copying and pasting URLs.

### Installation

1. Open Chrome and navigate to `chrome://extensions/`
2. Enable "Developer mode" in the top right corner
3. Click "Load unpacked" and select the `browser_extension` folder from this project
4. The extension will be installed and ready to use

### Usage

1. Make sure the IDM application is running
2. Right-click on any download link in Chrome
3. Select "Download with IDM" from the context menu
4. The download will start automatically in IDM

### Server Status

You can verify the IDM server is running by visiting: `http://127.0.0.1:8080/`

This will show a status page confirming the server is active and provide API documentation.

### Extension Files

- `manifest.json` - Extension configuration
- `background.js` - Handles context menu and communication with IDM
- `icon_readme.txt` - Instructions for creating an extension icon

## Testing

See `test_urls.md` for sample URLs to test the download functionality, including:
- Working test URLs for different file types
- Multi-part download testing
- Browser extension testing
- Troubleshooting common issues
