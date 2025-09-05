/**
 * Configuration Manager
 * Single Responsibility: Handle extension configuration
 * Follows: SRP, OCP (extensible configuration)
 */
class ConfigManager {
  constructor() {
    this.defaults = {
      apiBase: 'http://127.0.0.1:8080',
      notificationTimeout: 5000, // 5 seconds
      connectionCheckInterval: 30000, // 30 seconds
      maxRecentDownloads: 10,
      defaultParts: 6,
      autoDownloadYoutube: true,
      showProgressNotifications: true
    };
    
    this.config = { ...this.defaults };
    this.initialized = false;
  }

  /**
   * Initialize configuration from storage
   * @returns {Promise<void>}
   */
  async initialize() {
    if (this.initialized) return;

    try {
      const stored = await this._getStoredConfig();
      this.config = { ...this.defaults, ...stored };
      this.initialized = true;
    } catch (error) {
      console.warn('Failed to load stored config, using defaults:', error);
      this.initialized = true;
    }
  }

  /**
   * Get API base URL
   * @returns {string} API base URL
   */
  getApiBase() {
    return this.config.apiBase;
  }

  /**
   * Get notification timeout
   * @returns {number} Timeout in milliseconds
   */
  getNotificationTimeout() {
    return this.config.notificationTimeout;
  }

  /**
   * Get connection check interval
   * @returns {number} Interval in milliseconds
   */
  getConnectionCheckInterval() {
    return this.config.connectionCheckInterval;
  }

  /**
   * Get maximum recent downloads to show
   * @returns {number} Maximum recent downloads
   */
  getMaxRecentDownloads() {
    return this.config.maxRecentDownloads;
  }

  /**
   * Get default number of download parts
   * @returns {number} Default parts
   */
  getDefaultParts() {
    return this.config.defaultParts;
  }

  /**
   * Check if auto YouTube download is enabled
   * @returns {boolean} Auto download enabled
   */
  isAutoDownloadYouTubeEnabled() {
    return this.config.autoDownloadYoutube;
  }

  /**
   * Check if progress notifications are enabled
   * @returns {boolean} Progress notifications enabled
   */
  areProgressNotificationsEnabled() {
    return this.config.showProgressNotifications;
  }

  /**
   * Update configuration
   * @param {Object} updates - Configuration updates
   * @returns {Promise<void>}
   */
  async updateConfig(updates) {
    this.config = { ...this.config, ...updates };
    await this._saveConfig();
  }

  /**
   * Reset configuration to defaults
   * @returns {Promise<void>}
   */
  async resetToDefaults() {
    this.config = { ...this.defaults };
    await this._saveConfig();
  }

  /**
   * Get full configuration object
   * @returns {Object} Configuration object
   */
  getConfig() {
    return { ...this.config };
  }

  /**
   * Validate configuration
   * @param {Object} config - Configuration to validate
   * @returns {boolean} True if valid
   */
  validateConfig(config) {
    // Basic validation
    if (typeof config !== 'object') return false;
    
    // Check required string fields
    const stringFields = ['apiBase'];
    for (const field of stringFields) {
      if (config.hasOwnProperty(field) && typeof config[field] !== 'string') {
        return false;
      }
    }

    // Check required number fields
    const numberFields = ['notificationTimeout', 'connectionCheckInterval', 'maxRecentDownloads', 'defaultParts'];
    for (const field of numberFields) {
      if (config.hasOwnProperty(field) && (typeof config[field] !== 'number' || config[field] < 0)) {
        return false;
      }
    }

    // Check boolean fields
    const booleanFields = ['autoDownloadYoutube', 'showProgressNotifications'];
    for (const field of booleanFields) {
      if (config.hasOwnProperty(field) && typeof config[field] !== 'boolean') {
        return false;
      }
    }

    return true;
  }

  /**
   * Get stored configuration from Chrome storage
   * @returns {Promise<Object>} Stored configuration
   * @private
   */
  _getStoredConfig() {
    return new Promise((resolve, reject) => {
      chrome.storage.sync.get('idmConfig', (result) => {
        if (chrome.runtime.lastError) {
          reject(new Error(chrome.runtime.lastError.message));
          return;
        }
        resolve(result.idmConfig || {});
      });
    });
  }

  /**
   * Save configuration to Chrome storage
   * @returns {Promise<void>}
   * @private
   */
  _saveConfig() {
    return new Promise((resolve, reject) => {
      chrome.storage.sync.set({ idmConfig: this.config }, () => {
        if (chrome.runtime.lastError) {
          reject(new Error(chrome.runtime.lastError.message));
          return;
        }
        resolve();
      });
    });
  }
}

// Singleton instance
let instance = null;

/**
 * Get singleton config manager instance
 * @returns {ConfigManager} Config manager instance
 */
function getConfigManager() {
  if (!instance) {
    instance = new ConfigManager();
  }
  return instance;
}

// Export for ES6 modules
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { ConfigManager, getConfigManager };
} else {
  // Browser environment
  window.ConfigManager = ConfigManager;
  window.getConfigManager = getConfigManager;
}
