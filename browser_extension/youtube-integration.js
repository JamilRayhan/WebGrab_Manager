// YouTube Integration Script for IDM Extension
(function() {
  'use strict';

  // Check if already injected
  if (window.idmYouTubeIntegrated) {
    return;
  }
  window.idmYouTubeIntegrated = true;

  // Enhanced logging system
  const IDMLogger = {
    log: (message, data = null) => {
      const timestamp = new Date().toISOString();
      console.log(`[IDM-YouTube ${timestamp}] ${message}`, data || '');
    },
    error: (message, error = null) => {
      const timestamp = new Date().toISOString();
      console.error(`[IDM-YouTube ERROR ${timestamp}] ${message}`, error || '');
    },
    warn: (message, data = null) => {
      const timestamp = new Date().toISOString();
      console.warn(`[IDM-YouTube WARNING ${timestamp}] ${message}`, data || '');
    },
    debug: (message, data = null) => {
      const timestamp = new Date().toISOString();
      console.debug(`[IDM-YouTube DEBUG ${timestamp}] ${message}`, data || '');
    }
  };

  IDMLogger.log('IDM YouTube Integration loaded');

  // Dynamic format detection function
  async function getAvailableFormats(videoId) {
    IDMLogger.log('Detecting available formats for video:', videoId);
    
    try {
      // Try to get format info from IDM server
      const response = await fetch(`http://127.0.0.1:8080/video-info`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          url: `https://www.youtube.com/watch?v=${videoId}`
        })
      });

      if (response.ok) {
        const data = await response.json();
        IDMLogger.log('Format data received from server:', data);
        return data.formats || getDefaultFormats();
      } else {
        IDMLogger.warn('Server format detection failed, using defaults');
        return getDefaultFormats();
      }
    } catch (error) {
      IDMLogger.error('Error detecting formats:', error);
      return getDefaultFormats();
    }
  }

  // Default format map with common qualities
  function getDefaultFormats() {
    return {
      // Video formats with different qualities
      'video-2160p-mp4': { ext: 'mp4', type: 'video', quality: '2160p (4K)', description: '🎬 Video 4K (MP4) - Ultra HD' },
      'video-1440p-mp4': { ext: 'mp4', type: 'video', quality: '1440p (2K)', description: '🎬 Video 2K (MP4) - Quad HD' },
      'video-1080p-mp4': { ext: 'mp4', type: 'video', quality: '1080p', description: '🎬 Video Full HD (MP4) - Best Quality' },
      'video-720p-mp4': { ext: 'mp4', type: 'video', quality: '720p', description: '🎬 Video HD (MP4) - Good Quality' },
      'video-480p-mp4': { ext: 'mp4', type: 'video', quality: '480p', description: '🎬 Video (MP4) - Standard Quality' },
      'video-360p-mp4': { ext: 'mp4', type: 'video', quality: '360p', description: '🎬 Video (MP4) - Mobile Quality' },
      
      // WebM formats
      'video-1080p-webm': { ext: 'webm', type: 'video', quality: '1080p', description: '🎬 Video Full HD (WebM) - Smaller Size' },
      'video-720p-webm': { ext: 'webm', type: 'video', quality: '720p', description: '🎬 Video HD (WebM) - Smaller Size' },
      
      // Audio formats
      'audio-320k-mp3': { ext: 'mp3', type: 'audio', quality: '320kbps', description: '🎵 Audio (MP3) - High Quality' },
      'audio-256k-mp3': { ext: 'mp3', type: 'audio', quality: '256kbps', description: '🎵 Audio (MP3) - Good Quality' },
      'audio-128k-mp3': { ext: 'mp3', type: 'audio', quality: '128kbps', description: '🎵 Audio (MP3) - Standard Quality' },
      'audio-wav': { ext: 'wav', type: 'audio', quality: 'Lossless', description: '🎵 Audio (WAV) - Lossless Quality' },
      
      // Subtitles
      'subtitle': { ext: 'srt', type: 'subtitle', quality: 'All Languages', description: '📝 Subtitles (SRT)' }
    };
  }

  // Create download button for YouTube videos
  function createDownloadButton() {
    IDMLogger.log('Attempting to create download button');
    
    if (document.querySelector('#idm-download-btn')) {
      IDMLogger.debug('Download button already exists, skipping creation');
      return; // Button already exists
    }

    // Find the YouTube video actions container
    const actionsContainer = document.querySelector('#actions #top-level-buttons-computed');
    if (!actionsContainer) {
      IDMLogger.warn('Actions container not found, cannot create button');
      return;
    }

    IDMLogger.log('Actions container found, creating download button');

    // Create IDM download button
    const downloadBtn = document.createElement('button');
    downloadBtn.id = 'idm-download-btn';
    downloadBtn.className = 'yt-spec-button-shape-next yt-spec-button-shape-next--tonal yt-spec-button-shape-next--mono yt-spec-button-shape-next--size-m';
    downloadBtn.innerHTML = `
      <div class="yt-spec-button-shape-next__button-text-content">
        <span class="yt-spec-button-shape-next__button-text">
          📥 IDM Download
        </span>
      </div>
    `;

    // Style the button
    downloadBtn.style.cssText = `
      margin-left: 8px;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: white !important;
      border: none;
      border-radius: 18px;
      padding: 10px 16px;
      cursor: pointer;
      font-weight: 500;
      transition: all 0.3s ease;
      box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    `;

    // Hover effects
    downloadBtn.addEventListener('mouseenter', () => {
      downloadBtn.style.transform = 'translateY(-1px)';
      downloadBtn.style.boxShadow = '0 4px 8px rgba(0,0,0,0.15)';
    });

    downloadBtn.addEventListener('mouseleave', () => {
      downloadBtn.style.transform = 'translateY(0)';
      downloadBtn.style.boxShadow = '0 2px 4px rgba(0,0,0,0.1)';
    });

    // Click handler
    downloadBtn.addEventListener('click', () => {
      IDMLogger.log('Download button clicked');
      showDownloadModal();
    });

    // Insert the button
    actionsContainer.appendChild(downloadBtn);
    IDMLogger.log('Download button successfully created and added to page');
  }

  // Create download modal
  async function showDownloadModal() {
    IDMLogger.log('Showing download modal');
    
    // Remove existing modal
    const existingModal = document.querySelector('#idm-download-modal');
    if (existingModal) {
      existingModal.remove();
      IDMLogger.debug('Removed existing modal');
    }

    // Get video information
    const videoId = new URLSearchParams(window.location.search).get('v');
    const videoTitle = document.querySelector('h1.title yt-formatted-string')?.textContent || 
                      document.querySelector('#container h1')?.textContent || 
                      document.title;

    IDMLogger.log('Video info extracted:', { videoId, videoTitle });

    // Get available formats
    IDMLogger.log('Fetching available formats...');
    const availableFormats = await getAvailableFormats(videoId);
    
    // Generate format options HTML
    const formatOptionsHTML = Object.entries(availableFormats).map(([key, format]) => 
      `<button class="idm-download-option" data-format="${key}">
        ${format.description}
        <small class="idm-format-details">${format.quality ? `(${format.quality})` : ''}</small>
      </button>`
    ).join('');

    IDMLogger.log('Generated format options for modal', availableFormats);

    // Create modal
    const modal = document.createElement('div');
    modal.id = 'idm-download-modal';
    modal.innerHTML = `
      <div class="idm-modal-backdrop">
        <div class="idm-modal-content">
          <div class="idm-modal-header">
            <h3>📥 IDM Download Manager</h3>
            <button class="idm-modal-close">&times;</button>
          </div>
          <div class="idm-modal-body">
            <div class="idm-video-info">
              <img src="https://img.youtube.com/vi/${videoId}/mqdefault.jpg" alt="Video thumbnail" class="idm-thumbnail">
              <div class="idm-video-details">
                <h4>${videoTitle}</h4>
                <p>Video ID: ${videoId}</p>
              </div>
            </div>
            <div class="idm-download-options">
              <h4>Available Download Options:</h4>
              <div class="idm-option-group">
                ${formatOptionsHTML}
              </div>
            </div>
            <div class="idm-status" id="idm-status" style="display: none;">
              <p></p>
            </div>
          </div>
        </div>
      </div>
    `;

    // Style the modal
    const style = document.createElement('style');
    style.textContent = `
      #idm-download-modal {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        z-index: 10000;
        font-family: Roboto, Arial, sans-serif;
      }
      
      .idm-modal-backdrop {
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0, 0, 0, 0.8);
        display: flex;
        align-items: center;
        justify-content: center;
      }
      
      .idm-modal-content {
        background: #fff;
        border-radius: 12px;
        width: 90%;
        max-width: 600px;
        max-height: 80vh;
        overflow-y: auto;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
      }
      
      .idm-modal-header {
        padding: 20px;
        border-bottom: 1px solid #eee;
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 12px 12px 0 0;
      }
      
      .idm-modal-header h3 {
        margin: 0;
        font-size: 18px;
      }
      
      .idm-modal-close {
        background: none;
        border: none;
        font-size: 24px;
        color: white;
        cursor: pointer;
        padding: 0;
        width: 30px;
        height: 30px;
      }
      
      .idm-modal-body {
        padding: 20px;
      }
      
      .idm-video-info {
        display: flex;
        gap: 15px;
        margin-bottom: 20px;
        padding: 15px;
        background: #f9f9f9;
        border-radius: 8px;
      }
      
      .idm-thumbnail {
        width: 120px;
        height: 90px;
        object-fit: cover;
        border-radius: 4px;
      }
      
      .idm-video-details h4 {
        margin: 0 0 8px 0;
        font-size: 14px;
        line-height: 1.4;
      }
      
      .idm-video-details p {
        margin: 0;
        color: #666;
        font-size: 12px;
      }
      
      .idm-download-options h4 {
        margin-bottom: 15px;
        color: #333;
      }
      
      .idm-option-group {
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      
      .idm-download-option {
        padding: 12px 16px;
        border: 2px solid #e1e5e9;
        background: white;
        border-radius: 6px;
        cursor: pointer;
        transition: all 0.2s ease;
        text-align: left;
        font-size: 14px;
      }
      
      .idm-download-option:hover {
        border-color: #667eea;
        background: #f8f9ff;
        transform: translateY(-1px);
      }
      
      .idm-format-details {
        display: block;
        color: #666;
        font-size: 12px;
        margin-top: 4px;
        font-weight: normal;
      }
      
      .idm-status {
        margin-top: 15px;
        padding: 10px;
        border-radius: 4px;
        text-align: center;
      }
      
      .idm-status.success {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
      }
      
      .idm-status.error {
        background: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
      }
    `;
    
    document.head.appendChild(style);
    document.body.appendChild(modal);

    // Event listeners
    modal.querySelector('.idm-modal-close').addEventListener('click', () => {
      modal.remove();
    });

    modal.querySelector('.idm-modal-backdrop').addEventListener('click', (e) => {
      if (e.target === modal.querySelector('.idm-modal-backdrop')) {
        modal.remove();
      }
    });

    // Download option handlers
    modal.querySelectorAll('.idm-download-option').forEach(btn => {
      btn.addEventListener('click', () => {
        const format = btn.dataset.format;
        IDMLogger.log('Format selected for download:', format);
        downloadVideo(videoId, videoTitle, format, availableFormats[format]);
      });
    });
  }

  // Download video function
  async function downloadVideo(videoId, title, formatKey, formatInfo) {
    IDMLogger.log('Starting download process', { videoId, title, formatKey, formatInfo });
    
    const statusDiv = document.querySelector('#idm-status');
    statusDiv.style.display = 'block';
    statusDiv.className = 'idm-status';
    statusDiv.querySelector('p').textContent = 'Preparing download...';

    try {
      // Prepare download URL and filename
      const downloadUrl = `https://www.youtube.com/watch?v=${videoId}`;
      let filename = `${title.replace(/[^\w\s-]/g, '').trim()}`;
      
      // Add quality info to filename if available
      if (formatInfo.quality && formatInfo.quality !== 'All Languages' && formatInfo.quality !== 'Lossless') {
        filename += `_${formatInfo.quality.replace(/[^\w]/g, '')}`;
      }
      
      IDMLogger.log('Download parameters prepared', {
        downloadUrl,
        filename,
        formatKey,
        formatType: formatInfo.type,
        quality: formatInfo.quality,
        requestedExt: formatInfo.ext
      });

      statusDiv.querySelector('p').textContent = 'Sending to IDM server...';

      // Prepare request payload
      const payload = {
        url: downloadUrl,
        save_path: `~/Downloads/${filename}`,
        parts: 6,
        youtube: true,
        format: formatKey,
        formatType: formatInfo.type,
        requestedExt: formatInfo.ext,
        video_id: videoId,
        quality: formatInfo.quality,
        ext: formatInfo.ext
      };

      IDMLogger.log('Sending request to IDM server', payload);

      // Send to IDM
      const response = await fetch('http://127.0.0.1:8080/download', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload)
      });

      IDMLogger.log('IDM server response status:', response.status);

      if (response.ok) {
        const result = await response.json();
        IDMLogger.log('Download started successfully', result);
        
        statusDiv.className = 'idm-status success';
        statusDiv.querySelector('p').textContent = `✅ Download started!`;
        
        // Close modal after 3 seconds
        setTimeout(() => {
          const modal = document.querySelector('#idm-download-modal');
          if (modal) {
            modal.remove();
            IDMLogger.log('Modal closed after successful download');
          }
        }, 3000);
      } else {
        const errorText = await response.text();
        IDMLogger.error('IDM server responded with error', { status: response.status, error: errorText });
        throw new Error(`Server error: ${response.status} - ${errorText}`);
      }
    } catch (error) {
      IDMLogger.error('Download failed', error);
      
      statusDiv.className = 'idm-status error';
      
      if (error.name === 'TypeError' && error.message.includes('fetch')) {
        statusDiv.querySelector('p').textContent = '❌ Cannot connect to IDM server. Make sure IDM is running on port 8080.';
      } else {
        statusDiv.querySelector('p').textContent = `❌ Download failed: ${error.message}`;
      }
    }
  }

  // Initialize when page loads
  function initialize() {
    IDMLogger.log('Initializing YouTube integration', { pathname: window.location.pathname, href: window.location.href });
    
    // Only run on YouTube video pages
    if (window.location.pathname === '/watch') {
      IDMLogger.log('YouTube video page detected, setting up observers');
      
      // Wait for page to load
      const observer = new MutationObserver(() => {
        if (document.querySelector('#actions #top-level-buttons-computed')) {
          IDMLogger.debug('Actions container detected via observer');
          createDownloadButton();
        }
      });

      observer.observe(document.body, {
        childList: true,
        subtree: true
      });

      // Try to create button immediately if elements exist
      IDMLogger.log('Setting up delayed button creation attempts');
      setTimeout(() => {
        IDMLogger.debug('First delayed attempt to create button');
        createDownloadButton();
      }, 1000);
      setTimeout(() => {
        IDMLogger.debug('Second delayed attempt to create button');
        createDownloadButton();
      }, 3000);
    } else {
      IDMLogger.debug('Not a YouTube video page, skipping initialization');
    }
  }

  // Handle YouTube's SPA navigation
  let currentUrl = window.location.href;
  IDMLogger.log('Setting up URL change observer for SPA navigation');
  
  const urlObserver = new MutationObserver(() => {
    if (window.location.href !== currentUrl) {
      IDMLogger.log('URL change detected', { from: currentUrl, to: window.location.href });
      currentUrl = window.location.href;
      setTimeout(() => {
        IDMLogger.debug('Re-initializing after URL change');
        initialize();
      }, 500); // Delay to allow page to load
    }
  });

  urlObserver.observe(document.body, {
    childList: true,
    subtree: true
  });

  // Initial load
  IDMLogger.log('Starting initial initialization');
  initialize();
})();
