/**
 * Notification Service Implementation
 * Single Responsibility: Handle browser notifications
 * Follows: SRP, ISP (focused interface)
 */
class NotificationService {
  constructor(config) {
    this.config = config;
    this.iconPath = 'icons/icon48.png';
  }

  /**
   * Show a success notification
   * @param {string} title - Notification title
   * @param {string} message - Notification message
   * @returns {Promise<string>} Notification ID
   */
  async showSuccess(title, message) {
    return this._showNotification(title, message, 'success');
  }

  /**
   * Show an error notification
   * @param {string} title - Notification title
   * @param {string} message - Notification message
   * @returns {Promise<string>} Notification ID
   */
  async showError(title, message) {
    return this._showNotification(title, message, 'error');
  }

  /**
   * Show an info notification
   * @param {string} title - Notification title
   * @param {string} message - Notification message
   * @returns {Promise<string>} Notification ID
   */
  async showInfo(title, message) {
    return this._showNotification(title, message, 'info');
  }

  /**
   * Clear a notification
   * @param {string} notificationId - ID of notification to clear
   * @returns {Promise<void>}
   */
  async clearNotification(notificationId) {
    return new Promise((resolve) => {
      chrome.notifications.clear(notificationId, (wasCleared) => {
        resolve(wasCleared);
      });
    });
  }

  /**
   * Show notification with action buttons
   * @param {string} title - Notification title
   * @param {string} message - Notification message
   * @param {Array} buttons - Button configurations
   * @param {Function} onButtonClick - Button click handler
   * @returns {Promise<string>} Notification ID
   */
  async showWithButtons(title, message, buttons, onButtonClick) {
    return new Promise((resolve, reject) => {
      const notificationId = `idm_${Date.now()}`;
      
      chrome.notifications.create(notificationId, {
        type: 'basic',
        iconUrl: this.iconPath,
        title: title,
        message: message,
        buttons: buttons
      }, (createdId) => {
        if (chrome.runtime.lastError) {
          reject(new Error(chrome.runtime.lastError.message));
          return;
        }

        // Handle button clicks
        const listener = (notifId, buttonIndex) => {
          if (notifId === createdId) {
            onButtonClick(buttonIndex, createdId);
            chrome.notifications.onButtonClicked.removeListener(listener);
          }
        };

        chrome.notifications.onButtonClicked.addListener(listener);
        resolve(createdId);
      });
    });
  }

  /**
   * Private method to show notification
   * @param {string} title - Title
   * @param {string} message - Message  
   * @param {string} type - Notification type
   * @returns {Promise<string>} Notification ID
   * @private
   */
  _showNotification(title, message, type = 'info') {
    return new Promise((resolve, reject) => {
      const notificationId = `idm_${type}_${Date.now()}`;
      
      // Get appropriate icon based on type
      let iconUrl = this.iconPath;
      if (type === 'error') {
        iconUrl = 'icons/error.png';
      } else if (type === 'success') {
        iconUrl = 'icons/success.png';
      }

      chrome.notifications.create(notificationId, {
        type: 'basic',
        iconUrl: iconUrl,
        title: title,
        message: message
      }, (createdId) => {
        if (chrome.runtime.lastError) {
          reject(new Error(chrome.runtime.lastError.message));
          return;
        }
        
        // Auto-clear after delay
        setTimeout(() => {
          this.clearNotification(createdId);
        }, this.config.getNotificationTimeout());

        resolve(createdId);
      });
    });
  }

  /**
   * Show download progress notification
   * @param {string} filename - File being downloaded
   * @param {number} progress - Download progress (0-100)
   * @returns {Promise<string>} Notification ID
   */
  async showProgress(filename, progress) {
    const title = 'Download Progress';
    const message = `${filename}: ${Math.round(progress)}% complete`;
    
    return new Promise((resolve, reject) => {
      const notificationId = `idm_progress_${Date.now()}`;
      
      chrome.notifications.create(notificationId, {
        type: 'progress',
        iconUrl: this.iconPath,
        title: title,
        message: message,
        progress: Math.round(progress)
      }, (createdId) => {
        if (chrome.runtime.lastError) {
          reject(new Error(chrome.runtime.lastError.message));
          return;
        }
        resolve(createdId);
      });
    });
  }
}

// Export for ES6 modules
if (typeof module !== 'undefined' && module.exports) {
  module.exports = NotificationService;
}
