/**
 * SOLID-Compliant Background Script
 * Follows: SRP, OCP, LSP, ISP, DIP
 * 
 * Single Responsibility: Coordinates services and handles Chrome extension events
 * Dependency Inversion: Depends on service abstractions, not implementations
 */

// Import utilities and services
importScripts(
  'src/utils/ConfigManager.js',
  'src/utils/UrlUtils.js',
  'src/services/DownloadService.js',
  'src/services/NotificationService.js'
);

/**
 * Background Controller
 * Single Responsibility: Coordinate extension services and handle Chrome events
 */
class BackgroundController {
  constructor() {
    this.services = {};
    this.initialized = false;
  }

  /**
   * Initialize the background controller
   * Dependency Injection: Services injected through configuration
   */
  async initialize() {
    if (this.initialized) return;

    try {
      // Initialize configuration
      this.config = getConfigManager();
      await this.config.initialize();

      // Initialize services (Dependency Injection)
      this.services = {
        download: new DownloadService(this.config),
        notification: new NotificationService(this.config)
      };

      // Setup Chrome extension event handlers
      this.setupEventHandlers();

      // Initialize context menus
      await this.createContextMenus();

      // Start connection monitoring
      this.startConnectionMonitoring();

      this.initialized = true;
      console.log('IDM Extension: Background controller initialized');

    } catch (error) {
      console.error('IDM Extension: Failed to initialize:', error);
      throw error;
    }
  }

  /**
   * Setup Chrome extension event handlers
   * Single Responsibility: Only handle event binding
   */
  setupEventHandlers() {
    // Extension installed/updated
    chrome.runtime.onInstalled.addListener((details) => {
      this.handleInstalled(details);
    });

    // Context menu clicks
    chrome.contextMenus.onClicked.addListener((info, tab) => {
      this.handleContextMenuClick(info, tab);
    });

    // Download interception - MAIN AUTO-CAPTURE
    chrome.downloads.onCreated.addListener((downloadItem) => {
      this.handleDownloadCreated(downloadItem);
    });

    // Also intercept before download starts
    chrome.downloads.onDeterminingFilename.addListener((downloadItem, suggest) => {
      this.handleDownloadDeterminingFilename(downloadItem, suggest);
    });

    // Tab updates (for YouTube integration)
    chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
      this.handleTabUpdated(tabId, changeInfo, tab);
    });

    // Web request interception for downloadable content
    chrome.webRequest.onBeforeRequest.addListener(
      (details) => this.handleWebRequest(details),
      {
        urls: ["*://*/*"],
        types: ["xmlhttprequest", "other"]
      },
      ["requestBody"]
    );

    // Message handling from popup/content scripts
    chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
      this.handleMessage(message, sender, sendResponse);
      return true; // Keep message channel open for async responses
    });
  }

  /**
   * Handle extension installation
   * @param {Object} details - Installation details
   */
  async handleInstalled(details) {
    try {
      await this.services.notification.showSuccess(
        'IDM Extension Installed',
        'Right-click any download link to use IDM'
      );

      // Check IDM connection
      await this.checkConnection();

    } catch (error) {
      console.error('IDM Extension: Installation handler error:', error);
    }
  }

  /**
   * Handle context menu clicks
   * Open/Closed Principle: Easy to add new menu items without modification
   * @param {Object} info - Menu click info
   * @param {Object} tab - Tab info
   */
  async handleContextMenuClick(info, tab) {
    try {
      const handlers = {
        'download-with-idm': () => this.handleDownloadLink(info.linkUrl),
        'download-media-with-idm': () => this.handleDownloadMedia(info.srcUrl),
        'download-youtube-video': () => this.handleYouTubeDownload(tab),
        'download-page-with-idm': () => this.handleDownloadPage(tab)
      };

      const handler = handlers[info.menuItemId];
      if (handler) {
        await handler();
      } else {
        console.warn(`IDM Extension: Unknown menu item: ${info.menuItemId}`);
      }

    } catch (error) {
      console.error('IDM Extension: Context menu handler error:', error);
      await this.services.notification.showError(
        'Download Error',
        'Failed to process download request'
      );
    }
  }

  /**
   * Handle download link
   * @param {string} url - Download URL
   */
  async handleDownloadLink(url) {
    const filename = UrlUtils.getFilenameFromUrl(url);
    const cleanUrl = UrlUtils.cleanUrl(url);
    
    await this.downloadWithIDM(cleanUrl, filename);
  }

  /**
   * Handle media download
   * @param {string} url - Media URL
   */
  async handleDownloadMedia(url) {
    const filename = UrlUtils.getFilenameFromUrl(url);
    const cleanUrl = UrlUtils.cleanUrl(url);
    
    await this.downloadWithIDM(cleanUrl, filename);
  }

  /**
   * Handle YouTube video download
   * @param {Object} tab - Tab information
   */
  async handleYouTubeDownload(tab) {
    try {
      const videoId = UrlUtils.getYouTubeVideoId(tab.url);
      if (!videoId) {
        throw new Error('Could not extract YouTube video ID');
      }

      // Show download options notification
      await this.services.notification.showWithButtons(
        'YouTube Download',
        `Download options for video`,
        [
          { title: 'Best Video (MP4)' },
          { title: 'Audio Only (MP3)' },
          { title: '720p Video' },
          { title: '480p Video' }
        ],
        async (buttonIndex, notificationId) => {
          let format, extension, filename;
          
          switch(buttonIndex) {
            case 0:
              format = 'best[ext=mp4]/best';
              extension = 'mp4';
              filename = `youtube_${videoId}_best.${extension}`;
              break;
            case 1:
              format = 'bestaudio[ext=m4a]/bestaudio';
              extension = 'mp3';
              filename = `youtube_${videoId}_audio.${extension}`;
              break;
            case 2:
              format = 'best[height<=720][ext=mp4]/best[height<=720]';
              extension = 'mp4';
              filename = `youtube_${videoId}_720p.${extension}`;
              break;
            case 3:
              format = 'best[height<=480][ext=mp4]/best[height<=480]';
              extension = 'mp4';
              filename = `youtube_${videoId}_480p.${extension}`;
              break;
          }
          
          // Use the original YouTube URL, not a custom format
          await this.downloadWithIDM(tab.url, filename, {
            youtube: true,
            format: format
          });

          await this.services.notification.clearNotification(notificationId);
        }
      );

    } catch (error) {
      console.error('IDM Extension: YouTube download error:', error);
      await this.services.notification.showError(
        'YouTube Download Error',
        'Failed to process YouTube video'
      );
    }
  }

  /**
   * Handle page download
   * @param {Object} tab - Tab information
   */
  async handleDownloadPage(tab) {
    const filename = `${tab.title || 'page'}.html`;
    await this.downloadWithIDM(tab.url, filename);
  }

  /**
   * Download with IDM service
   * Single Responsibility: Only coordinate download with services
   * @param {string} url - Download URL
   * @param {string} filename - Target filename
   * @param {Object} options - Download options
   */
  async downloadWithIDM(url, filename, options = {}) {
    try {
      // Check if IDM is available
      const isAvailable = await this.services.download.isAvailable();
      if (!isAvailable) {
        throw new Error('IDM is not running');
      }

      // Add download
      const result = await this.services.download.addDownload(url, filename, {
        parts: this.config.getDefaultParts(),
        ...options
      });

      // Show success notification
      await this.services.notification.showSuccess(
        'Download Started',
        `${filename} added to IDM queue`
      );

      // Update badge
      this.updateBadge('✓', '#4CAF50', 3000);

    } catch (error) {
      console.error('IDM Extension: Download error:', error);
      
      // Show error notification
      await this.services.notification.showError(
        'Download Failed',
        error.message || 'Make sure IDM is running and try again'
      );

      // Update badge to show error
      this.updateBadge('✗', '#F44336', 5000);
    }
  }

  /**
   * Handle browser download interception - AUTO-CAPTURE
   * @param {Object} downloadItem - Download item from Chrome
   */
  async handleDownloadCreated(downloadItem) {
    try {
      console.log('IDM Extension: Intercepting download:', downloadItem.url);
      
      // Cancel the browser download immediately
      chrome.downloads.cancel(downloadItem.id);
      
      // Extract filename and clean URL
      const filename = downloadItem.filename || UrlUtils.getFilenameFromUrl(downloadItem.url);
      const cleanUrl = UrlUtils.cleanUrl(downloadItem.url);
      
      // Send to IDM automatically
      await this.downloadWithIDM(cleanUrl, filename, {
        originalDownloadId: downloadItem.id,
        intercepted: true
      });

      console.log('IDM Extension: Download redirected to IDM successfully');

    } catch (error) {
      console.error('IDM Extension: Download interception error:', error);
      // If IDM fails, allow browser to handle it
      // chrome.downloads.resume(downloadItem.id); // This might not work after cancel
    }
  }

  /**
   * Handle download filename determination - EARLY INTERCEPTION
   * @param {Object} downloadItem - Download item
   * @param {Function} suggest - Suggest callback
   */
  async handleDownloadDeterminingFilename(downloadItem, suggest) {
    try {
      // Check if IDM is available
      const isAvailable = await this.services.download.isAvailable();
      
      if (isAvailable && UrlUtils.isDownloadableUrl(downloadItem.url)) {
        console.log('IDM Extension: Early interception of download:', downloadItem.url);
        
        // Cancel download before it starts
        suggest({ cancel: true });
        
        // Send to IDM
        const filename = downloadItem.filename || UrlUtils.getFilenameFromUrl(downloadItem.url);
        await this.downloadWithIDM(downloadItem.url, filename, {
          earlyIntercepted: true
        });
        
        return;
      }
      
      // Let browser handle if IDM not available or not downloadable
      suggest({});
      
    } catch (error) {
      console.error('IDM Extension: Early interception error:', error);
      suggest({}); // Let browser handle
    }
  }

  /**
   * Handle web requests for automatic download detection
   * @param {Object} details - Request details
   */
  async handleWebRequest(details) {
    try {
      // Only process if IDM is available
      const isAvailable = await this.services.download.isAvailable();
      if (!isAvailable) return;

      // Check for downloadable content type
      if (this.isDownloadableRequest(details)) {
        console.log('IDM Extension: Detected downloadable request:', details.url);
        
        // Add small delay to let the request complete
        setTimeout(async () => {
          const filename = UrlUtils.getFilenameFromUrl(details.url);
          await this.downloadWithIDM(details.url, filename, {
            webRequestIntercepted: true
          });
        }, 100);
      }

    } catch (error) {
      console.error('IDM Extension: Web request handler error:', error);
    }
  }

  /**
   * Check if web request is for downloadable content
   * @param {Object} details - Request details
   * @returns {boolean} True if downloadable
   */
  isDownloadableRequest(details) {
    // Check URL for downloadable file extensions
    if (UrlUtils.isDownloadableUrl(details.url)) {
      return true;
    }

    // Check for specific patterns that indicate downloads
    const downloadIndicators = [
      'download',
      'attachment',
      'file',
      'export',
      'backup'
    ];

    const url = details.url.toLowerCase();
    return downloadIndicators.some(indicator => url.includes(indicator));
  }

  /**
   * Handle tab updates (for YouTube integration)
   * @param {number} tabId - Tab ID
   * @param {Object} changeInfo - Change information
   * @param {Object} tab - Tab information
   */
  async handleTabUpdated(tabId, changeInfo, tab) {
    // Only process completed page loads
    if (changeInfo.status !== 'complete' || !tab.url) return;

    // Check if it's a YouTube video page
    if (UrlUtils.isYouTubeVideo(tab.url)) {
      try {
        // Inject YouTube integration script
        await chrome.scripting.executeScript({
          target: { tabId: tabId },
          files: ['youtube-integration.js']
        });
      } catch (error) {
        // Ignore errors if script already injected or permission denied
        console.debug('IDM Extension: YouTube script injection skipped:', error.message);
      }
    }
  }

  /**
   * Handle messages from popup/content scripts
   * @param {Object} message - Message object
   * @param {Object} sender - Sender information
   * @param {Function} sendResponse - Response callback
   */
  async handleMessage(message, sender, sendResponse) {
    try {
      const handlers = {
        'check-connection': async () => {
          const isAvailable = await this.services.download.isAvailable();
          return { connected: isAvailable };
        },
        
        'get-downloads': async () => {
          const downloads = await this.services.download.getDownloads();
          return { downloads };
        },
        
        'add-download': async () => {
          const { url, filename, options } = message.data;
          await this.downloadWithIDM(url, filename, options);
          return { success: true };
        },

        'get-config': async () => {
          return { config: this.config.getConfig() };
        }
      };

      const handler = handlers[message.action];
      if (handler) {
        const response = await handler();
        sendResponse(response);
      } else {
        sendResponse({ error: `Unknown action: ${message.action}` });
      }

    } catch (error) {
      console.error('IDM Extension: Message handler error:', error);
      sendResponse({ error: error.message });
    }
  }

  /**
   * Create context menus
   * Open/Closed Principle: Easy to extend with new menu items
   */
  async createContextMenus() {
    return new Promise((resolve) => {
      chrome.contextMenus.removeAll(() => {
        const menuItems = [
          {
            id: "download-with-idm",
            title: "Download with IDM",
            contexts: ["link"],
            targetUrlPatterns: ["*://*/*"]
          },
          {
            id: "download-media-with-idm",
            title: "Download with IDM",
            contexts: ["image", "video", "audio"],
            targetUrlPatterns: ["*://*/*"]
          },
          {
            id: "download-youtube-video",
            title: "Download YouTube Video with IDM",
            contexts: ["page"],
            documentUrlPatterns: ["*://*.youtube.com/watch*", "*://*.youtu.be/*"]
          },
          {
            id: "download-page-with-idm",
            title: "Download Current Page with IDM",
            contexts: ["page"]
          }
        ];

        let created = 0;
        menuItems.forEach(item => {
          chrome.contextMenus.create(item, () => {
            created++;
            if (created === menuItems.length) {
              resolve();
            }
          });
        });
      });
    });
  }

  /**
   * Check IDM connection and update badge
   */
  async checkConnection() {
    try {
      const isAvailable = await this.services.download.isAvailable();
      
      if (isAvailable) {
        chrome.action.setBadgeText({ text: '' });
        chrome.action.setTitle({ title: 'IDM Download Manager - Connected' });
      } else {
        chrome.action.setBadgeText({ text: '!' });
        chrome.action.setBadgeBackgroundColor({ color: '#FF9800' });
        chrome.action.setTitle({ title: 'IDM Download Manager - Not Connected' });
      }

    } catch (error) {
      console.error('IDM Extension: Connection check error:', error);
    }
  }

  /**
   * Start periodic connection monitoring
   */
  startConnectionMonitoring() {
    // Initial check
    this.checkConnection();

    // Periodic checks
    setInterval(() => {
      this.checkConnection();
    }, this.config.getConnectionCheckInterval());
  }

  /**
   * Update extension badge
   * @param {string} text - Badge text
   * @param {string} color - Badge color
   * @param {number} clearAfter - Clear after milliseconds
   */
  updateBadge(text, color, clearAfter = 0) {
    chrome.action.setBadgeText({ text });
    chrome.action.setBadgeBackgroundColor({ color });

    if (clearAfter > 0) {
      setTimeout(() => {
        chrome.action.setBadgeText({ text: '' });
      }, clearAfter);
    }
  }
}

// Initialize background controller
const backgroundController = new BackgroundController();
backgroundController.initialize().catch(error => {
  console.error('IDM Extension: Fatal initialization error:', error);
});

// Export for testing (if needed)
if (typeof module !== 'undefined' && module.exports) {
  module.exports = BackgroundController;
}
