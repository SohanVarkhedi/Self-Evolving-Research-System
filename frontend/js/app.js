/**
 * EvoResearch Main Application
 * SPA router, initialization, and global state.
 */

let currentPage = 'search';

/** Navigate to a page */
function navigateTo(page) {
  // Stop tracking on page switch
  Tracker.stopTracking();

  // Hide all pages
  document.querySelectorAll('.page-view').forEach(p => p.classList.add('hidden'));

  // Show target page
  const target = document.getElementById(`page-${page}`);
  if (target) {
    target.classList.remove('hidden');
  }

  // Update nav
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  const activeNav = document.querySelector(`.nav-item[data-page="${page}"]`);
  if (activeNav) activeNav.classList.add('active');

  currentPage = page;

  // Load data for the page
  switch (page) {
    case 'search':
      loadSearchRecommendations();
      break;
    case 'recommendations':
      loadRecommendations();
      break;
    case 'analytics':
      loadAnalytics();
      break;
    case 'research-path':
      loadResearchPath();
      break;
    case 'profile':
      loadProfile();
      break;
  }

  // Close mobile sidebar
  document.getElementById('sidebar').classList.remove('open');
  document.getElementById('sidebar-overlay').classList.remove('active');
}

/** Load user profile page */
async function loadProfile() {
  const el = document.getElementById('profile-content');
  try {
    const profile = await Api.getProfile();

    const avatar = profile.username.charAt(0).toUpperCase();

    let topicWeightsHtml = '';
    if (profile.topic_weights && Object.keys(profile.topic_weights).length > 0) {
      const sorted = Object.entries(profile.topic_weights).sort((a, b) => b[1] - a[1]);
      topicWeightsHtml = sorted.map(([topic, weight]) => {
        const pct = (weight * 100).toFixed(0);
        return `
          <div class="interest-bar">
            <span class="bar-label">${topic}</span>
            <div class="bar-track">
              <div class="bar-fill" style="width:${pct}%"></div>
            </div>
            <span class="bar-value">${pct}%</span>
          </div>
        `;
      }).join('');
    }

    el.innerHTML = `
      <div class="profile-header">
        <div class="profile-avatar-lg">${avatar}</div>
        <div class="profile-info">
          <h2>${profile.username}</h2>
          <div class="profile-level">${profile.user_level} · ${profile.total_interactions} interactions</div>
        </div>
      </div>

      <div class="preferences-grid">
        <div class="pref-card">
          <h3>Expertise Level</h3>
          <div class="level-selector">
            <button class="level-btn ${profile.user_level === 'beginner' ? 'active' : ''}"
                    onclick="updateLevel('beginner', this)">🌱 Beginner</button>
            <button class="level-btn ${profile.user_level === 'intermediate' ? 'active' : ''}"
                    onclick="updateLevel('intermediate', this)">⚡ Intermediate</button>
            <button class="level-btn ${profile.user_level === 'advanced' ? 'active' : ''}"
                    onclick="updateLevel('advanced', this)">🚀 Advanced</button>
          </div>
        </div>

        <div class="pref-card">
          <h3>Account Info</h3>
          <div style="font-size:13px; color:var(--text-secondary);">
            <p><strong>User ID:</strong> <span style="font-family:var(--font-mono);font-size:11px;">${profile.user_id}</span></p>
            <p style="margin-top:8px;"><strong>Member since:</strong> ${profile.member_since ? new Date(profile.member_since).toLocaleDateString() : 'N/A'}</p>
          </div>
        </div>
      </div>

      ${topicWeightsHtml ? `
        <div class="pref-card mt-6">
          <h3>Interest Profile</h3>
          <div class="interest-bars">
            ${topicWeightsHtml}
          </div>
        </div>
      ` : ''}
    `;

    // Update sidebar
    document.getElementById('sidebar-avatar').textContent = avatar;
    document.getElementById('sidebar-username').textContent = profile.username;
    document.getElementById('sidebar-level').textContent = profile.user_level;

  } catch (e) {
    el.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon">⚠️</div>
        <h3>Failed to load profile</h3>
        <p>${e.message}</p>
      </div>
    `;
  }
}

async function updateLevel(level, btn) {
  try {
    await Api.updateProfile({ user_level: level });
    document.querySelectorAll('.level-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('sidebar-level').textContent = level;
    showToast(`Level updated to ${level}`);
  } catch (e) {
    showToast('Failed to update level');
  }
}

/** Toggle mobile sidebar */
function toggleSidebar() {
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebar-overlay');
  sidebar.classList.toggle('open');
  overlay.classList.toggle('active');
}

/** Toast notification */
function showToast(message) {
  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.textContent = message;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 3000);
}

/** Initialize the app after login */
function initApp() {
  document.getElementById('login-page').classList.add('hidden');
  document.getElementById('app-wrapper').classList.remove('hidden');

  // Init tracker
  Tracker.init();

  // Update sidebar with user info
  const user = getCurrentUser();
  if (user) {
    document.getElementById('sidebar-avatar').textContent = user.username.charAt(0).toUpperCase();
    document.getElementById('sidebar-username').textContent = user.username;
  }

  // Navigate to search
  navigateTo('search');

  // Load profile in background
  Api.getProfile().then(profile => {
    document.getElementById('sidebar-level').textContent = profile.user_level;
  }).catch(() => {});
}

/** Boot sequence */
document.addEventListener('DOMContentLoaded', () => {
  if (isLoggedIn()) {
    initApp();
  }

  // Allow Enter key on login
  document.getElementById('login-password').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') handleLogin();
  });
});
