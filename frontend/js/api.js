/**
 * EvoResearch API Client
 * Centralized fetch wrapper with auth headers.
 */
const API_BASE = 'http://localhost:8000/api';

const Api = {
  /** Get stored credentials */
  _getAuth() {
    const creds = sessionStorage.getItem('evo_creds');
    if (!creds) return null;
    return JSON.parse(creds);
  },

  /** Build headers with Basic Auth */
  _headers() {
    const h = { 'Content-Type': 'application/json' };
    const creds = this._getAuth();
    if (creds) {
      h['Authorization'] = 'Basic ' + btoa(`${creds.username}:${creds.password}`);
    }
    return h;
  },

  /** Generic fetch wrapper */
  async _fetch(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const config = {
      headers: this._headers(),
      ...options,
    };
    try {
      const res = await fetch(url, config);
      if (res.status === 401) {
        sessionStorage.removeItem('evo_creds');
        location.reload();
        return null;
      }
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `HTTP ${res.status}`);
      }
      return await res.json();
    } catch (e) {
      console.error(`API Error [${endpoint}]:`, e);
      throw e;
    }
  },

  // ── Auth ──────────────────────────────────────────────────
  async login(username, password) {
    return this._fetch('/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
  },

  async register(username, password) {
    return this._fetch('/register', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
  },

  // ── Search ────────────────────────────────────────────────
  async search(query, mode = 'auto', sessionId = '') {
    return this._fetch('/search', {
      method: 'POST',
      body: JSON.stringify({ query, mode, session_id: sessionId }),
    });
  },

  // ── Interactions ──────────────────────────────────────────
  async trackInteraction(data) {
    return this._fetch('/track-interaction', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  // ── Recommendations ───────────────────────────────────────
  async getRecommendations() {
    return this._fetch('/recommend');
  },

  // ── Research Path ─────────────────────────────────────────
  async getResearchPath() {
    return this._fetch('/research-path');
  },

  // ── Profile ───────────────────────────────────────────────
  async getProfile() {
    return this._fetch('/user-profile');
  },

  async updateProfile(data) {
    return this._fetch('/user-profile', {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  },

  // ── Analytics ─────────────────────────────────────────────
  async getAnalytics() {
    return this._fetch('/analytics');
  },

  // ── Health ────────────────────────────────────────────────
  async health() {
    return this._fetch('/health');
  },
};
