/**
 * PRM4U API Client for JavaScript (Node.js)
 * ==========================================
 *
 * Zero dependencies — uses built-in fetch (Node 18+).
 * For older Node versions, install node-fetch.
 *
 * Usage:
 *   const PRM4U = require('./prm4u');
 *   const api = new PRM4U('YOUR_API_KEY');
 *
 *   const balance = await api.balance();
 *   console.log(`Balance: $${balance.balance}`);
 */

class PRM4UError extends Error {
  constructor(message) {
    super(message);
    this.name = 'PRM4UError';
  }
}

class PRM4U {
  /**
   * Create a new PRM4U API client.
   * @param {string} apiKey - Your API key from prm4u.com dashboard
   * @param {string} [apiUrl] - API endpoint (default: https://prm4u.com/api/v2)
   */
  constructor(apiKey, apiUrl) {
    this.apiKey = apiKey;
    this.apiUrl = apiUrl || 'https://prm4u.com/api/v2';
  }

  /**
   * Send a POST request to the API.
   * @param {object} params - Request parameters
   * @returns {Promise<object|array>} Parsed JSON response
   * @throws {PRM4UError} If the API returns an error
   */
  async _request(params) {
    params.key = this.apiKey;

    const body = new URLSearchParams(params).toString();

    const resp = await fetch(this.apiUrl, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
        'User-Agent': 'PRM4U-JS-Client/1.0',
      },
      body,
    });

    const result = await resp.json();

    if (result && typeof result === 'object' && !Array.isArray(result) && result.error) {
      throw new PRM4UError(result.error);
    }

    return result;
  }

  // ── Services ──────────────────────────────────────────────

  /**
   * Get all available services.
   * @returns {Promise<Array>} List of services
   *
   * @example
   * const services = await api.services();
   * services.forEach(s => {
   *   console.log(`[${s.service}] ${s.name} — $${s.rate}/1K`);
   * });
   */
  async services() {
    return this._request({ action: 'services' });
  }

  // ── Orders ────────────────────────────────────────────────

  /**
   * Place a new order.
   * @param {object} options - Order parameters
   * @param {number} options.service - Service ID (required)
   * @param {string} options.link - Target URL (required)
   * @param {number} [options.quantity] - Number of units
   * @param {number} [options.runs] - Drip-feed runs
   * @param {number} [options.interval] - Minutes between runs
   * @param {string} [options.keywords] - SEO keywords (newline-separated)
   * @param {string} [options.comments] - Custom comments (newline-separated)
   * @param {string} [options.username] - Target username (subscriptions)
   * @param {number} [options.min] - Min per post (subscriptions)
   * @param {number} [options.max] - Max per post (subscriptions)
   * @param {number} [options.delay] - Delay in minutes (subscriptions)
   * @param {string} [options.expiry] - Expiry date dd/mm/yyyy (subscriptions)
   * @param {string} [options.country] - Country code (web traffic)
   * @param {number} [options.device] - Device type 1-5 (web traffic)
   * @param {number} [options.type_of_traffic] - Traffic source 1-3 (web traffic)
   * @param {string} [options.google_keyword] - Google keyword (web traffic)
   * @param {string} [options.referring_url] - Referrer URL (web traffic)
   * @param {number} [options.answer_number] - Poll answer (poll invites)
   * @param {string} [options.groups] - Group links (newline-separated)
   * @returns {Promise<{order: number}>} Order ID
   *
   * @example
   * const result = await api.addOrder({
   *   service: 1,
   *   link: 'https://instagram.com/username',
   *   quantity: 1000
   * });
   * console.log(`Order #${result.order} placed!`);
   */
  async addOrder(options) {
    const params = { action: 'add', ...options };
    // Remove undefined values
    Object.keys(params).forEach(k => params[k] === undefined && delete params[k]);
    return this._request(params);
  }

  /**
   * Check status of a single order.
   * @param {number} orderId - Order ID
   * @returns {Promise<{charge: string, start_count: string, status: string, remains: string, currency: string}>}
   */
  async orderStatus(orderId) {
    return this._request({ action: 'status', order: orderId });
  }

  /**
   * Check status of multiple orders (max 100).
   * @param {number[]} orderIds - Array of order IDs
   * @returns {Promise<object>} Object keyed by order ID
   */
  async ordersStatus(orderIds) {
    return this._request({ action: 'status', orders: orderIds.slice(0, 100).join(',') });
  }

  // ── Refills ───────────────────────────────────────────────

  /**
   * Request a refill for a single order.
   * @param {number} orderId - Order ID
   * @returns {Promise<{refill: number}>} Refill ID
   */
  async createRefill(orderId) {
    return this._request({ action: 'refill', order: orderId });
  }

  /**
   * Request refills for multiple orders (max 100).
   * @param {number[]} orderIds - Array of order IDs
   * @returns {Promise<Array>}
   */
  async createRefills(orderIds) {
    return this._request({ action: 'refill', orders: orderIds.slice(0, 100).join(',') });
  }

  /**
   * Check refill status.
   * @param {number} refillId - Refill ID
   * @returns {Promise<{status: string}>}
   */
  async refillStatus(refillId) {
    return this._request({ action: 'refill_status', refill: refillId });
  }

  /**
   * Check multiple refill statuses (max 100).
   * @param {number[]} refillIds - Array of refill IDs
   * @returns {Promise<Array>}
   */
  async refillsStatus(refillIds) {
    return this._request({ action: 'refill_status', refills: refillIds.slice(0, 100).join(',') });
  }

  // ── Cancel ────────────────────────────────────────────────

  /**
   * Cancel one or more orders (max 100).
   * @param {number[]} orderIds - Array of order IDs
   * @returns {Promise<Array>}
   */
  async cancelOrders(orderIds) {
    return this._request({ action: 'cancel', orders: orderIds.slice(0, 100).join(',') });
  }

  // ── Balance ───────────────────────────────────────────────

  /**
   * Check your account balance.
   * @returns {Promise<{balance: string, currency: string}>}
   *
   * @example
   * const info = await api.balance();
   * console.log(`$${info.balance} ${info.currency}`);
   */
  async balance() {
    return this._request({ action: 'balance' });
  }
}

module.exports = PRM4U;
module.exports.PRM4UError = PRM4UError;
