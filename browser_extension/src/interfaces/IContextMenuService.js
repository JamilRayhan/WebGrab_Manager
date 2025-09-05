/**
 * Context Menu Service Interface
 * Single Responsibility: Define context menu operations contract
 */
class IContextMenuService {
  /**
   * Initialize context menus
   * @returns {Promise<void>}
   */
  async initialize() {
    throw new Error('Method must be implemented');
  }

  /**
   * Handle context menu click
   * @param {Object} info - Click info from chrome.contextMenus
   * @param {Object} tab - Tab info
   * @returns {Promise<void>}
   */
  async handleMenuClick(info, tab) {
    throw new Error('Method must be implemented');
  }

  /**
   * Update menu items
   * @param {Array} menuItems - Array of menu item configurations
   * @returns {Promise<void>}
   */
  async updateMenus(menuItems) {
    throw new Error('Method must be implemented');
  }
}

// Export for ES6 modules  
if (typeof module !== 'undefined' && module.exports) {
  module.exports = IContextMenuService;
}
