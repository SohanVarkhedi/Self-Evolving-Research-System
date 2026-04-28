/**
 * EvoResearch Behavior Tracker
 * Tracks scroll depth, time on page, clicks, and copy events.
 * Batches and sends data to the backend.
 */

const Tracker = {
  _startTime: null,
  _currentQuery: '',
  _scrollDepth: 0,
  _copyCount: 0,
  _clickedResults: [],
  _sendTimer: null,

  /** Start tracking for a query result */
  startTracking(query) {
    this._currentQuery = query;
    this._startTime = Date.now();
    this._scrollDepth = 0;
    this._copyCount = 0;
    this._clickedResults = [];

    // Clear previous timer
    if (this._sendTimer) clearInterval(this._sendTimer);

    // Send tracking data every 15 seconds
    this._sendTimer = setInterval(() => this._send(), 15000);
  },

  /** Stop tracking and send final data */
  stopTracking() {
    if (this._sendTimer) {
      clearInterval(this._sendTimer);
      this._sendTimer = null;
    }
    this._send();
  },

  /** Record a click on a result */
  recordClick(resultId) {
    this._clickedResults.push(resultId);
  },

  /** Record a copy event */
  recordCopy() {
    this._copyCount++;
  },

  /** Update scroll depth */
  updateScrollDepth(depth) {
    this._scrollDepth = Math.max(this._scrollDepth, depth);
  },

  /** Send tracking data to backend */
  async _send() {
    if (!this._currentQuery || !this._startTime) return;

    const timeSpent = (Date.now() - this._startTime) / 1000;

    try {
      await Api.trackInteraction({
        query: this._currentQuery,
        clicked_result: this._clickedResults.join(','),
        time_spent: timeSpent,
        scroll_depth: this._scrollDepth,
        copy_event: this._copyCount,
        session_id: getSessionId(),
      });
    } catch (e) {
      // Silent fail for tracking
    }
  },

  /** Initialize global event listeners */
  init() {
    // Scroll depth tracking
    window.addEventListener('scroll', () => {
      const scrollTop = window.scrollY;
      const docHeight = document.documentElement.scrollHeight - window.innerHeight;
      if (docHeight > 0) {
        this.updateScrollDepth(scrollTop / docHeight);
      }
    }, { passive: true });

    // Copy event tracking
    document.addEventListener('copy', () => {
      this.recordCopy();
    });

    // Send data before leaving
    window.addEventListener('beforeunload', () => {
      this.stopTracking();
    });
  },
};
