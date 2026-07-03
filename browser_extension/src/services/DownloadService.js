/**
 * Download Service Implementation
 * Single Responsibility: Handle download operations with IDM API
 * Follows: SRP, DIP (depends on config abstraction)
 */
class DownloadService {
  constructor(config) {
    this.config = config;
    this.apiBase = config.getApiBase();
  }

  /**
   * Add a download to IDM
   * @param {string} url - Download URL
   * @param {string} filename - Target filename
   * @param {Object} options - Download options
   * @returns {Promise<Object>} Download result
   */
  async addDownload(url, filename, options = {}) {
    try {
      // Fetch the configured download folder from server
      let downloadFolder = '~/Downloads';
      try {
        const folderResponse = await fetch(`${this.apiBase}/config/download-folder`);
        if (folderResponse.ok) {
          const folderData = await folderResponse.json();
          downloadFolder = folderData.download_folder || '~/Downloads';
        }
      } catch (e) {
        console.warn('Could not fetch download folder from server, using default:', e);
      }

      const downloadData = {
        url: url,
        save_path: filename ? `${downloadFolder}/${filename}` : undefined,
        parts: options.parts || 6,
        ...options
      };

      const response = await fetch(`${this.apiBase}/download`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(downloadData)
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      throw new Error(`Download failed: ${error.message}`);
    }
  }

  /**
   * Get current downloads from IDM
   * @returns {Promise<Array>} List of downloads
   */
  async getDownloads() {
    try {
      const response = await fetch(`${this.apiBase}/downloads`);
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const data = await response.json();
      return data.downloads || [];
    } catch (error) {
      throw new Error(`Failed to get downloads: ${error.message}`);
    }
  }

  /**
   * Check if IDM service is available
   * @returns {Promise<boolean>} Service availability
   */
  async isAvailable() {
    try {
      const response = await fetch(`${this.apiBase}/downloads`, {
        method: 'GET',
        signal: AbortSignal.timeout(5000) // 5 second timeout
      });
      return response.ok;
    } catch (error) {
      return false;
    }
  }

  /**
   * Get download by ID
   * @param {string} downloadId - Download ID
   * @returns {Promise<Object>} Download information
   */
  async getDownload(downloadId) {
    try {
      const downloads = await this.getDownloads();
      return downloads.find(d => d.id === downloadId) || null;
    } catch (error) {
      throw new Error(`Failed to get download ${downloadId}: ${error.message}`);
    }
  }

  /**
   * Control download (start/pause/resume/cancel)
   * @param {string} downloadId - Download ID
   * @param {string} action - Control action
   * @returns {Promise<Object>} Control result
   */
  async controlDownload(downloadId, action) {
    try {
      const validActions = ['start', 'pause', 'resume', 'cancel'];
      if (!validActions.includes(action)) {
        throw new Error(`Invalid action: ${action}`);
      }

      const response = await fetch(`${this.apiBase}/download/${downloadId}/${action}`, {
        method: 'POST'
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      throw new Error(`Failed to ${action} download: ${error.message}`);
    }
  }
}

// Export for ES6 modules
if (typeof module !== 'undefined' && module.exports) {
  module.exports = DownloadService;
}
