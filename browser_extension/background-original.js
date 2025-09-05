// IDM Download Manager Extension Background Script
const IDM_API_BASE = 'http://127.0.0.1:8080';

// Initialize extension
chrome.runtime.onInstalled.addListener(() => {
  console.log('IDM Download Manager Extension installed');
  createContextMenus();
  checkIDMConnection();
});

// Create context menu items
function createContextMenus() {
  // Remove existing menus
  chrome.contextMenus.removeAll(() => {
    // Download with IDM for links
    chrome.contextMenus.create({
      id: "download-with-idm",
      title: "Download with IDM",
      contexts: ["link"],
      targetUrlPatterns: ["*://*/*"]
    });

    // Download with IDM for media (images, videos, audio)
    chrome.contextMenus.create({
      id: "download-media-with-idm",
      title: "Download with IDM",
      contexts: ["image", "video", "audio"],
      targetUrlPatterns: ["*://*/*"]
    });

    // YouTube video download
    chrome.contextMenus.create({
      id: "download-youtube-video",
      title: "Download YouTube Video with IDM",
      contexts: ["page"],
      documentUrlPatterns: ["*://*.youtube.com/watch*", "*://*.youtu.be/*"]
    });

    // Download current page
    chrome.contextMenus.create({
      id: "download-page-with-idm",
      title: "Download Current Page with IDM",
      contexts: ["page"]
    });
  });
}

// Handle context menu clicks
chrome.contextMenus.onClicked.addListener((info, tab) => {
  let downloadUrl = "";
  let filename = "";

  switch (info.menuItemId) {
    case "download-with-idm":
      downloadUrl = info.linkUrl;
      filename = getFilenameFromUrl(downloadUrl);
      break;
    case "download-media-with-idm":
      downloadUrl = info.srcUrl;
      filename = getFilenameFromUrl(downloadUrl);
      break;
    case "download-youtube-video":
      handleYouTubeDownload(tab);
      return;
    case "download-page-with-idm":
      downloadUrl = tab.url;
      filename = `${tab.title}.html`;
      break;
  }

  if (downloadUrl) {
    sendToIDM(downloadUrl, filename);
  }
});

// Handle YouTube video download
function handleYouTubeDownload(tab) {
  chrome.scripting.executeScript({
    target: { tabId: tab.id },
    function: extractYouTubeInfo
  }, (results) => {
    if (results && results[0] && results[0].result) {
      const videoInfo = results[0].result;
      showYouTubeDownloadOptions(videoInfo);
    } else {
      showNotification('Error', 'Could not extract YouTube video information');
    }
  });
}

// Function to be injected into YouTube page
function extractYouTubeInfo() {
  const videoId = new URLSearchParams(window.location.search).get('v');
  const title = document.querySelector('h1.title yt-formatted-string')?.textContent || 
               document.querySelector('#container h1')?.textContent || 
               document.title;
  
  return {
    videoId: videoId,
    title: title,
    url: window.location.href,
    thumbnailUrl: `https://img.youtube.com/vi/${videoId}/maxresdefault.jpg`
  };
}

// Show YouTube download options
function showYouTubeDownloadOptions(videoInfo) {
  // Store video info for popup
  chrome.storage.local.set({ youtubeVideoInfo: videoInfo });
  
  // Show notification with options
  chrome.notifications.create({
    type: 'basic',
    iconUrl: 'icons/icon48.png',
    title: 'YouTube Download Available',
    message: `Click the IDM icon to download: ${videoInfo.title}`,
    buttons: [
      { title: 'Download Video' },
      { title: 'Download Audio Only' }
    ]
  }, (notificationId) => {
    // Handle notification button clicks
    chrome.notifications.onButtonClicked.addListener((notifId, buttonIndex) => {
      if (notifId === notificationId) {
        if (buttonIndex === 0) {
          // Download video - use yt-dlp format
          const downloadUrl = `youtube:${videoInfo.videoId}`;
          sendToIDM(downloadUrl, `${videoInfo.title}.mp4`, { youtube: true, format: 'video' });
        } else if (buttonIndex === 1) {
          // Download audio only
          const downloadUrl = `youtube:${videoInfo.videoId}`;
          sendToIDM(downloadUrl, `${videoInfo.title}.mp3`, { youtube: true, format: 'audio' });
        }
        chrome.notifications.clear(notifId);
      }
    });
  });
}

// Send download request to IDM
async function sendToIDM(url, filename = "", options = {}) {
  try {
    // First check if IDM is running
    const healthCheck = await fetch(`${IDM_API_BASE}/downloads`, { method: 'GET' });
    if (!healthCheck.ok) {
      throw new Error('IDM not running');
    }

    // Prepare download data
    const downloadData = {
      url: url,
      save_path: filename ? `~/Downloads/${filename}` : undefined,
      parts: 6,
      ...options
    };

    // Send to IDM
    const response = await fetch(`${IDM_API_BASE}/download`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(downloadData)
    });

    if (response.ok) {
      const result = await response.json();
      showNotification('Download Started', `${filename || 'File'} added to IDM queue`);
      
      // Update badge
      chrome.action.setBadgeText({ text: '✓' });
      chrome.action.setBadgeBackgroundColor({ color: '#4CAF50' });
      setTimeout(() => chrome.action.setBadgeText({ text: '' }), 3000);
      
    } else {
      throw new Error('Failed to add download to IDM');
    }
  } catch (error) {
    console.error('IDM Error:', error);
    showNotification('IDM Error', 'Make sure IDM is running and try again');
    
    // Update badge to show error
    chrome.action.setBadgeText({ text: '✗' });
    chrome.action.setBadgeBackgroundColor({ color: '#F44336' });
    setTimeout(() => chrome.action.setBadgeText({ text: '' }), 5000);
  }
}

// Check IDM connection
async function checkIDMConnection() {
  try {
    const response = await fetch(`${IDM_API_BASE}/downloads`);
    if (response.ok) {
      chrome.action.setBadgeText({ text: '' });
      chrome.action.setTitle({ title: 'IDM Download Manager - Connected' });
    } else {
      throw new Error('IDM not responding');
    }
  } catch (error) {
    chrome.action.setBadgeText({ text: '!' });
    chrome.action.setBadgeBackgroundColor({ color: '#FF9800' });
    chrome.action.setTitle({ title: 'IDM Download Manager - Not Connected' });
  }
}

// Show notification
function showNotification(title, message) {
  chrome.notifications.create({
    type: 'basic',
    iconUrl: 'icons/icon48.png',
    title: title,
    message: message
  });
}

// Utility function to extract filename from URL
function getFilenameFromUrl(url) {
  try {
    const urlObj = new URL(url);
    const pathname = urlObj.pathname;
    const filename = pathname.split('/').pop();
    return filename || 'download';
  } catch {
    return 'download';
  }
}

// Intercept downloads and redirect to IDM
chrome.downloads.onCreated.addListener((downloadItem) => {
  // Cancel the browser download
  chrome.downloads.cancel(downloadItem.id);
  
  // Send to IDM instead
  sendToIDM(downloadItem.url, downloadItem.filename);
});

// Monitor tab changes for YouTube
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.status === 'complete' && tab.url && 
      (tab.url.includes('youtube.com/watch') || tab.url.includes('youtu.be/'))) {
    // Inject YouTube integration
    chrome.scripting.executeScript({
      target: { tabId: tabId },
      files: ['youtube-integration.js']
    }).catch(() => {
      // Ignore errors if script already injected
    });
  }
});

// Periodic IDM connection check
setInterval(checkIDMConnection, 30000); // Check every 30 seconds
