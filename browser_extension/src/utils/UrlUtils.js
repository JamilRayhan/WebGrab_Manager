/**
 * URL Utilities
 * Single Responsibility: Handle URL parsing and validation
 * Follows: SRP, pure functions
 */
class UrlUtils {
  /**
   * Extract filename from URL
   * @param {string} url - URL to extract filename from
   * @returns {string} Extracted filename
   */
  static getFilenameFromUrl(url) {
    try {
      const urlObj = new URL(url);
      const pathname = urlObj.pathname;
      const filename = pathname.split('/').pop();
      
      // Remove query parameters from filename
      const cleanFilename = filename.split('?')[0];
      
      return cleanFilename || 'download';
    } catch (error) {
      return 'download';
    }
  }

  /**
   * Check if URL is valid
   * @param {string} url - URL to validate
   * @returns {boolean} True if valid URL
   */
  static isValidUrl(url) {
    try {
      new URL(url);
      return true;
    } catch {
      return false;
    }
  }

  /**
   * Check if URL is downloadable content
   * @param {string} url - URL to check
   * @returns {boolean} True if downloadable
   */
  static isDownloadableUrl(url) {
    if (!this.isValidUrl(url)) return false;

    const downloadableExtensions = [
      // Archives
      'zip', 'rar', '7z', 'tar', 'gz', 'bz2',
      // Documents
      'pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx',
      // Media
      'mp3', 'mp4', 'avi', 'mkv', 'mov', 'jpg', 'jpeg', 'png', 'gif',
      // Software
      'exe', 'msi', 'deb', 'rpm', 'dmg', 'pkg',
      // Data
      'json', 'xml', 'csv', 'sql'
    ];

    const filename = this.getFilenameFromUrl(url);
    const extension = this.getFileExtension(filename);
    
    return downloadableExtensions.includes(extension.toLowerCase());
  }

  /**
   * Get file extension from filename
   * @param {string} filename - Filename to extract extension from
   * @returns {string} File extension (without dot)
   */
  static getFileExtension(filename) {
    const parts = filename.split('.');
    return parts.length > 1 ? parts.pop() : '';
  }

  /**
   * Check if URL is YouTube video
   * @param {string} url - URL to check
   * @returns {boolean} True if YouTube video URL
   */
  static isYouTubeVideo(url) {
    if (!this.isValidUrl(url)) return false;

    const youtubePatterns = [
      /^https?:\/\/(www\.)?youtube\.com\/watch\?v=[\w-]+/,
      /^https?:\/\/(www\.)?youtu\.be\/[\w-]+/,
      /^https?:\/\/(www\.)?youtube\.com\/embed\/[\w-]+/,
      /^https?:\/\/(www\.)?youtube\.com\/v\/[\w-]+/
    ];

    return youtubePatterns.some(pattern => pattern.test(url));
  }

  /**
   * Extract YouTube video ID from URL
   * @param {string} url - YouTube URL
   * @returns {string|null} Video ID or null if not found
   */
  static getYouTubeVideoId(url) {
    if (!this.isYouTubeVideo(url)) return null;

    const patterns = [
      /(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/|youtube\.com\/v\/)([^&\n?#]+)/
    ];

    for (const pattern of patterns) {
      const match = url.match(pattern);
      if (match && match[1]) {
        return match[1];
      }
    }

    return null;
  }

  /**
   * Clean URL by removing tracking parameters
   * @param {string} url - URL to clean
   * @returns {string} Cleaned URL
   */
  static cleanUrl(url) {
    try {
      const urlObj = new URL(url);
      
      // Remove common tracking parameters
      const trackingParams = [
        'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content',
        'gclid', 'fbclid', 'ref', 'source', 'campaign'
      ];

      trackingParams.forEach(param => {
        urlObj.searchParams.delete(param);
      });

      return urlObj.toString();
    } catch {
      return url;
    }
  }

  /**
   * Get domain from URL
   * @param {string} url - URL to extract domain from
   * @returns {string} Domain or empty string if invalid
   */
  static getDomain(url) {
    try {
      const urlObj = new URL(url);
      return urlObj.hostname;
    } catch {
      return '';
    }
  }

  /**
   * Check if URL is from specific domain
   * @param {string} url - URL to check
   * @param {string} domain - Domain to match
   * @returns {boolean} True if URL is from domain
   */
  static isFromDomain(url, domain) {
    const urlDomain = this.getDomain(url);
    return urlDomain === domain || urlDomain.endsWith(`.${domain}`);
  }

  /**
   * Normalize URL for consistent handling
   * @param {string} url - URL to normalize
   * @returns {string} Normalized URL
   */
  static normalizeUrl(url) {
    try {
      // Add protocol if missing
      if (!url.match(/^https?:\/\//)) {
        url = `https://${url}`;
      }

      const urlObj = new URL(url);
      
      // Remove default ports
      if ((urlObj.protocol === 'https:' && urlObj.port === '443') ||
          (urlObj.protocol === 'http:' && urlObj.port === '80')) {
        urlObj.port = '';
      }

      // Remove trailing slash from pathname if it's just '/'
      if (urlObj.pathname === '/') {
        urlObj.pathname = '';
      }

      return urlObj.toString();
    } catch {
      return url;
    }
  }
}

// Export for ES6 modules
if (typeof module !== 'undefined' && module.exports) {
  module.exports = UrlUtils;
} else {
  // Browser environment
  window.UrlUtils = UrlUtils;
}
