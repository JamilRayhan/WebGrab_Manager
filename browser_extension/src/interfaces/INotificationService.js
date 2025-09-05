/**
 * Notification Service Interface
 * Single Responsibility: Define notification operations contract
 */
class INotificationService {
  /**
   * Show a success notification
   * @param {string} title - Notification title
   * @param {string} message - Notification message
   * @returns {Promise<string>} Notification ID
   */
  async showSuccess(title, message) {
    throw new Error('Method must be implemented');
  }

  /**
   * Show an error notification
   * @param {string} title - Notification title
   * @param {string} message - Notification message
   * @returns {Promise<string>} Notification ID
   */
  async showError(title, message) {
    throw new Error('Method must be implemented');
  }

  /**
   * Show an info notification
   * @param {string} title - Notification title
   * @param {string} message - Notification message
   * @returns {Promise<string>} Notification ID
   */
  async showInfo(title, message) {
    throw new Error('Method must be implemented');
  }

  /**
   * Clear a notification
   * @param {string} notificationId - ID of notification to clear
   * @returns {Promise<void>}
   */
  async clearNotification(notificationId) {
    throw new Error('Method must be implemented');
  }
}

// Export for ES6 modules
if (typeof module !== 'undefined' && module.exports) {
  module.exports = INotificationService;
}
