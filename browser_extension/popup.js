// IDM Extension Popup JavaScript
const IDM_API_BASE = 'http://127.0.0.1:8080';

document.addEventListener('DOMContentLoaded', function() {
    initializePopup();
});

async function initializePopup() {
    // Check IDM connection
    await checkConnection();
    
    // Load current tab info
    await loadTabInfo();
    
    // Load downloads
    await loadRecentDownloads();
    
    // Setup event listeners
    setupEventListeners();
}

function setupEventListeners() {
    // Quick download
    document.getElementById('download-btn').addEventListener('click', handleQuickDownload);
    document.getElementById('url-input').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            handleQuickDownload();
        }
    });
    
    // Tab actions
    document.getElementById('download-page-btn').addEventListener('click', handleDownloadPage);
    document.getElementById('download-media-btn').addEventListener('click', handleFindMedia);
    
    // YouTube actions
    document.getElementById('download-video-btn').addEventListener('click', () => handleYouTubeDownload('video'));
    document.getElementById('download-audio-btn').addEventListener('click', () => handleYouTubeDownload('audio'));
    
    // Action buttons
    document.getElementById('open-idm-btn').addEventListener('click', handleOpenIDM);
    document.getElementById('downloads-folder-btn').addEventListener('click', handleOpenDownloadsFolder);
    document.getElementById('settings-btn').addEventListener('click', handleSettings);
    document.getElementById('help-btn').addEventListener('click', handleHelp);
}

async function checkConnection() {
    const statusElement = document.getElementById('connection-status');
    
    try {
        const response = await fetch(`${IDM_API_BASE}/downloads`);
        if (response.ok) {
            statusElement.textContent = '✅ Connected to IDM';
            statusElement.className = 'status connected';
        } else {
            throw new Error('IDM not responding');
        }
    } catch (error) {
        statusElement.textContent = '❌ IDM not running';
        statusElement.className = 'status disconnected';
    }
}

async function loadTabInfo() {
    try {
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        const tabInfo = document.getElementById('tab-info');
        const tabActions = document.getElementById('tab-actions');
        
        if (tab) {
            tabInfo.innerHTML = `
                <p class="tab-title">${tab.title}</p>
                <p>${new URL(tab.url).hostname}</p>
            `;
            tabActions.style.display = 'block';
            
            // Check if it's YouTube
            if (tab.url.includes('youtube.com/watch') || tab.url.includes('youtu.be/')) {
                await loadYouTubeInfo(tab);
            }
        }
    } catch (error) {
        console.error('Error loading tab info:', error);
    }
}

async function loadYouTubeInfo(tab) {
    try {
        const results = await chrome.scripting.executeScript({
            target: { tabId: tab.id },
            function: extractYouTubeInfo
        });
        
        if (results && results[0] && results[0].result) {
            const videoInfo = results[0].result;
            showYouTubeSection(videoInfo);
        }
    } catch (error) {
        console.error('Error extracting YouTube info:', error);
    }
}

function extractYouTubeInfo() {
    const videoId = new URLSearchParams(window.location.search).get('v');
    const title = document.querySelector('h1.title yt-formatted-string')?.textContent || 
                 document.querySelector('#container h1')?.textContent || 
                 document.title;
    
    return {
        videoId: videoId,
        title: title,
        url: window.location.href,
        thumbnailUrl: `https://img.youtube.com/vi/${videoId}/mqdefault.jpg`
    };
}

function showYouTubeSection(videoInfo) {
    const youtubeSection = document.getElementById('youtube-section');
    const videoThumb = document.getElementById('video-thumb');
    const videoTitle = document.getElementById('video-title');
    const videoId = document.getElementById('video-id');
    
    videoThumb.src = videoInfo.thumbnailUrl;
    videoTitle.textContent = videoInfo.title;
    videoId.textContent = `ID: ${videoInfo.videoId}`;
    
    youtubeSection.style.display = 'block';
    
    // Store video info for download handlers
    youtubeSection.dataset.videoId = videoInfo.videoId;
    youtubeSection.dataset.videoTitle = videoInfo.title;
}

async function loadRecentDownloads() {
    try {
        const response = await fetch(`${IDM_API_BASE}/downloads`);
        if (response.ok) {
            const data = await response.json();
            displayDownloads(data.downloads || []);
        }
    } catch (error) {
        document.getElementById('downloads-list').innerHTML = '<p>Could not load downloads</p>';
    }
}

function displayDownloads(downloads) {
    const downloadsList = document.getElementById('downloads-list');
    
    if (downloads.length === 0) {
        downloadsList.innerHTML = '<p>No recent downloads</p>';
        return;
    }
    
    const recentDownloads = downloads.slice(0, 5); // Show only 5 most recent
    
    downloadsList.innerHTML = recentDownloads.map(download => {
        const progress = download.progress || 0;
        return `
            <div class="download-item">
                <div class="download-name">${download.filename}</div>
                <div class="download-status ${download.status}">${download.status}</div>
            </div>
            ${progress > 0 && progress < 100 ? `
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ${progress}%"></div>
                </div>
            ` : ''}
        `;
    }).join('');
}

async function handleQuickDownload() {
    const urlInput = document.getElementById('url-input');
    const url = urlInput.value.trim();
    
    if (!url) {
        showNotification('Please enter a URL');
        return;
    }
    
    try {
        const response = await fetch(`${IDM_API_BASE}/download`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                url: url,
                parts: 6
            })
        });
        
        if (response.ok) {
            showNotification('Download started!');
            urlInput.value = '';
            await loadRecentDownloads();
        } else {
            throw new Error('Failed to start download');
        }
    } catch (error) {
        showNotification('Error: ' + error.message);
    }
}

async function handleDownloadPage() {
    try {
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        
        const response = await fetch(`${IDM_API_BASE}/download`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                url: tab.url,
                save_path: `~/Downloads/${tab.title}.html`,
                parts: 1
            })
        });
        
        if (response.ok) {
            showNotification('Page download started!');
            await loadRecentDownloads();
        } else {
            throw new Error('Failed to start page download');
        }
    } catch (error) {
        showNotification('Error: ' + error.message);
    }
}

async function handleFindMedia() {
    try {
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        
        // Inject script to find media on the page
        const results = await chrome.scripting.executeScript({
            target: { tabId: tab.id },
            function: findMediaOnPage
        });
        
        if (results && results[0] && results[0].result && results[0].result.length > 0) {
            const mediaUrls = results[0].result;
            showMediaSelectionDialog(mediaUrls);
        } else {
            showNotification('No media found on this page');
        }
    } catch (error) {
        showNotification('Error finding media: ' + error.message);
    }
}

function findMediaOnPage() {
    const mediaElements = [];
    
    // Find images
    document.querySelectorAll('img').forEach(img => {
        if (img.src && img.src.startsWith('http')) {
            mediaElements.push({
                type: 'image',
                url: img.src,
                alt: img.alt || 'Image'
            });
        }
    });
    
    // Find videos
    document.querySelectorAll('video').forEach(video => {
        if (video.src && video.src.startsWith('http')) {
            mediaElements.push({
                type: 'video',
                url: video.src,
                alt: 'Video'
            });
        }
    });
    
    // Find audio
    document.querySelectorAll('audio').forEach(audio => {
        if (audio.src && audio.src.startsWith('http')) {
            mediaElements.push({
                type: 'audio',
                url: audio.src,
                alt: 'Audio'
            });
        }
    });
    
    return mediaElements.slice(0, 10); // Limit to 10 items
}

function showMediaSelectionDialog(mediaUrls) {
    // This would open a new dialog/popup for media selection
    // For now, just download the first few items
    mediaUrls.slice(0, 3).forEach(async (media, index) => {
        setTimeout(async () => {
            try {
                await fetch(`${IDM_API_BASE}/download`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        url: media.url,
                        parts: 3
                    })
                });
            } catch (error) {
                console.error('Error downloading media:', error);
            }
        }, index * 1000); // Stagger downloads
    });
    
    showNotification(`Started downloading ${Math.min(3, mediaUrls.length)} media files`);
}

async function handleYouTubeDownload(format) {
    const youtubeSection = document.getElementById('youtube-section');
    const videoId = youtubeSection.dataset.videoId;
    const videoTitle = youtubeSection.dataset.videoTitle;
    
    if (!videoId) {
        showNotification('Video information not available');
        return;
    }
    
    try {
        const filename = `${videoTitle.replace(/[^\w\s-]/g, '').trim()}`;
        const formatKey = format === 'video' ? 'video-1080p-mp4' : 'audio-320k-mp3';
        const requestedExt = format === 'video' ? 'mp4' : 'mp3';
        
        const response = await fetch(`${IDM_API_BASE}/download`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                url: `https://www.youtube.com/watch?v=${videoId}`,
                save_path: `~/Downloads/${filename}`,
                parts: 6,
                youtube: true,
                format: formatKey,
                formatType: format,
                requestedExt: requestedExt
            })
        });
        
        if (response.ok) {
            showNotification(`YouTube ${format} download started!`);
            await loadRecentDownloads();
        } else {
            throw new Error('Failed to start YouTube download');
        }
    } catch (error) {
        showNotification('Error: ' + error.message);
    }
}

function handleOpenIDM() {
    // This would ideally open the IDM desktop application
    showNotification('IDM should be running in the background');
}

function handleOpenDownloadsFolder() {
    chrome.downloads.showDefaultFolder();
}

function handleSettings() {
    // Open extension options page
    chrome.runtime.openOptionsPage();
}

function handleHelp() {
    chrome.tabs.create({
        url: 'https://github.com/your-repo/IDM-Extension/wiki'
    });
}

function showNotification(message) {
    // Create a temporary notification in the popup
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 10px;
        left: 50%;
        transform: translateX(-50%);
        background: #333;
        color: white;
        padding: 8px 16px;
        border-radius: 4px;
        font-size: 12px;
        z-index: 1000;
        opacity: 0;
        transition: opacity 0.3s ease;
    `;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    // Fade in
    setTimeout(() => notification.style.opacity = '1', 10);
    
    // Remove after 3 seconds
    setTimeout(() => {
        notification.style.opacity = '0';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}
