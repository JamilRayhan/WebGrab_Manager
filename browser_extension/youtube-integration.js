// YouTube Integration Script for IDM Extension
(function() {
  'use strict';

  // Check if already injected
  if (window.idmYouTubeIntegrated) {
    return;
  }
  window.idmYouTubeIntegrated = true;

  console.log('IDM YouTube Integration loaded');

  // Create download button for YouTube videos
  function createDownloadButton() {
    if (document.querySelector('#idm-download-btn')) {
      return; // Button already exists
    }

    // Find the YouTube video actions container
    const actionsContainer = document.querySelector('#actions #top-level-buttons-computed');
    if (!actionsContainer) {
      return;
    }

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
      showDownloadModal();
    });

    // Insert the button
    actionsContainer.appendChild(downloadBtn);
  }

  // Create download modal
  function showDownloadModal() {
    // Remove existing modal
    const existingModal = document.querySelector('#idm-download-modal');
    if (existingModal) {
      existingModal.remove();
    }

    // Get video information
    const videoId = new URLSearchParams(window.location.search).get('v');
    const videoTitle = document.querySelector('h1.title yt-formatted-string')?.textContent || 
                      document.querySelector('#container h1')?.textContent || 
                      document.title;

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
              <h4>Download Options:</h4>
              <div class="idm-option-group">
                <button class="idm-download-option" data-format="video-mp4">
                  🎬 Video (MP4) - Best Quality
                </button>
                <button class="idm-download-option" data-format="video-webm">
                  🎬 Video (WebM) - Smaller Size
                </button>
                <button class="idm-download-option" data-format="audio-mp3">
                  🎵 Audio Only (MP3)
                </button>
                <button class="idm-download-option" data-format="audio-wav">
                  🎵 Audio Only (WAV) - High Quality
                </button>
                <button class="idm-download-option" data-format="subtitle">
                  📝 Subtitles (SRT)
                </button>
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
        downloadVideo(videoId, videoTitle, format);
      });
    });
  }

  // Download video function
  async function downloadVideo(videoId, title, format) {
    const statusDiv = document.querySelector('#idm-status');
    statusDiv.style.display = 'block';
    statusDiv.className = 'idm-status';
    statusDiv.querySelector('p').textContent = 'Starting download...';

    try {
      // Prepare download URL based on format
      let downloadUrl = `https://www.youtube.com/watch?v=${videoId}`;
      let filename = `${title.replace(/[^\w\s-]/g, '').trim()}`;
      
      const formatMap = {
        'video-mp4': { ext: 'mp4', type: 'video' },
        'video-webm': { ext: 'webm', type: 'video' },
        'audio-mp3': { ext: 'mp3', type: 'audio' },
        'audio-wav': { ext: 'wav', type: 'audio' },
        'subtitle': { ext: 'srt', type: 'subtitle' }
      };

      const selectedFormat = formatMap[format];
      filename += `.${selectedFormat.ext}`;

      // Send to IDM
      const response = await fetch('http://127.0.0.1:8080/download', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          url: downloadUrl,
          save_path: `~/Downloads/${filename}`,
          parts: 6,
          youtube: true,
          format: selectedFormat.type,
          video_id: videoId
        })
      });

      if (response.ok) {
        const result = await response.json();
        statusDiv.className = 'idm-status success';
        statusDiv.querySelector('p').textContent = '✅ Download started in IDM! Check your Downloads folder.';
        
        // Close modal after 2 seconds
        setTimeout(() => {
          document.querySelector('#idm-download-modal')?.remove();
        }, 2000);
      } else {
        throw new Error('Failed to start download');
      }
    } catch (error) {
      statusDiv.className = 'idm-status error';
      statusDiv.querySelector('p').textContent = '❌ Error: Make sure IDM is running and try again.';
      console.error('IDM Download Error:', error);
    }
  }

  // Initialize when page loads
  function initialize() {
    // Only run on YouTube video pages
    if (window.location.pathname === '/watch') {
      // Wait for page to load
      const observer = new MutationObserver(() => {
        if (document.querySelector('#actions #top-level-buttons-computed')) {
          createDownloadButton();
        }
      });

      observer.observe(document.body, {
        childList: true,
        subtree: true
      });

      // Try to create button immediately if elements exist
      setTimeout(createDownloadButton, 1000);
      setTimeout(createDownloadButton, 3000);
    }
  }

  // Handle YouTube's SPA navigation
  let currentUrl = window.location.href;
  const urlObserver = new MutationObserver(() => {
    if (window.location.href !== currentUrl) {
      currentUrl = window.location.href;
      setTimeout(initialize, 500); // Delay to allow page to load
    }
  });

  urlObserver.observe(document.body, {
    childList: true,
    subtree: true
  });

  // Initial load
  initialize();
})();
