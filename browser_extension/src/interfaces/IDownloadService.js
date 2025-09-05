/**
 * Download Service Interface
 * Single Responsibility: Define download operations contract
 */
class IDownloadService {
  /**
   * Add a download to IDM
   * @param {string} url - Download URL
   * @param {string} filename - Target filename
   * @param {Object} options - Download options
   * @returns {Promise<Object>} Download result
   */
  async addDownload(url, filename, options = {}) {
    throw new Error('Method must be implemented');
  }

  /**
   * Get current downloads from IDM
   * @returns {Promise<Array>} List of downloads
   */
  async getDownloads() {
    throw new Error('Method must be implemented');
  }

  /**
   * Check if IDM service is available
   * @returns {Promise<boolean>} Service availability
   */
  async isAvailable() {
    throw new Error('Method must be implemented');
  }
}

// Export for ES6 modules
if (typeof module !== 'undefined' && module.exports) {
  module.exports = IDownloadService;
}
