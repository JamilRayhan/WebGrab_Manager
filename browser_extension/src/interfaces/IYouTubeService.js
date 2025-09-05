/**
 * YouTube Service Interface
 * Single Responsibility: Define YouTube integration operations contract
 */
class IYouTubeService {
  /**
   * Extract video information from YouTube page
   * @param {number} tabId - Chrome tab ID
   * @returns {Promise<Object>} Video information
   */
  async extractVideoInfo(tabId) {
    throw new Error('Method must be implemented');
  }

  /**
   * Show download options for YouTube video
   * @param {Object} videoInfo - Video information object
   * @returns {Promise<void>}
   */
  async showDownloadOptions(videoInfo) {
    throw new Error('Method must be implemented');
  }

  /**
   * Download YouTube video
   * @param {string} videoId - YouTube video ID
   * @param {string} format - Download format (video/audio)
   * @param {string} title - Video title
   * @returns {Promise<Object>} Download result
   */
  async downloadVideo(videoId, format, title) {
    throw new Error('Method must be implemented');
  }

  /**
   * Check if URL is a YouTube video
   * @param {string} url - URL to check
   * @returns {boolean} True if YouTube video URL
   */
  isYouTubeVideo(url) {
    throw new Error('Method must be implemented');
  }

  /**
   * Inject integration script into YouTube page
   * @param {number} tabId - Chrome tab ID
   * @returns {Promise<void>}
   */
  async injectIntegrationScript(tabId) {
    throw new Error('Method must be implemented');
  }
}

// Export for ES6 modules
if (typeof module !== 'undefined' && module.exports) {
  module.exports = IYouTubeService;
}
