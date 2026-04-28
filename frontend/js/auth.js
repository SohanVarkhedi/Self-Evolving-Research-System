/**
 * EvoResearch Auth Module
 * Handles login, register, and session management.
 */

function showLogin() {
  document.getElementById('login-form').classList.remove('hidden');
  document.getElementById('register-form').classList.add('hidden');
  document.getElementById('login-error').classList.add('hidden');
}

function showRegister() {
  document.getElementById('login-form').classList.add('hidden');
  document.getElementById('register-form').classList.remove('hidden');
  document.getElementById('register-error').classList.add('hidden');
}

async function handleLogin() {
  const username = document.getElementById('login-username').value.trim();
  const password = document.getElementById('login-password').value.trim();
  const errorEl = document.getElementById('login-error');

  if (!username || !password) {
    errorEl.textContent = 'Please enter username and password';
    errorEl.classList.remove('hidden');
    return;
  }

  try {
    // Store creds first for API calls
    sessionStorage.setItem('evo_creds', JSON.stringify({ username, password }));

    const res = await Api.login(username, password);
    if (res.status !== 'ok') {
      sessionStorage.removeItem('evo_creds');
      errorEl.textContent = res.status.replace('error: ', '');
      errorEl.classList.remove('hidden');
      return;
    }

    sessionStorage.setItem('evo_user', JSON.stringify(res));
    initApp();
  } catch (e) {
    sessionStorage.removeItem('evo_creds');
    errorEl.textContent = 'Connection failed. Is the server running?';
    errorEl.classList.remove('hidden');
  }
}

async function handleRegister() {
  const username = document.getElementById('reg-username').value.trim();
  const password = document.getElementById('reg-password').value.trim();
  const errorEl = document.getElementById('register-error');

  if (!username || !password) {
    errorEl.textContent = 'Please fill all fields';
    errorEl.classList.remove('hidden');
    return;
  }

  if (password.length < 4) {
    errorEl.textContent = 'Password must be at least 4 characters';
    errorEl.classList.remove('hidden');
    return;
  }

  try {
    sessionStorage.setItem('evo_creds', JSON.stringify({ username, password }));
    const res = await Api.register(username, password);

    if (res.status !== 'ok') {
      sessionStorage.removeItem('evo_creds');
      errorEl.textContent = res.status.replace('error: ', '');
      errorEl.classList.remove('hidden');
      return;
    }

    sessionStorage.setItem('evo_user', JSON.stringify(res));
    initApp();
  } catch (e) {
    sessionStorage.removeItem('evo_creds');
    errorEl.textContent = 'Connection failed. Is the server running?';
    errorEl.classList.remove('hidden');
  }
}

function handleLogout() {
  sessionStorage.removeItem('evo_creds');
  sessionStorage.removeItem('evo_user');
  sessionStorage.removeItem('evo_session');
  document.getElementById('app-wrapper').classList.add('hidden');
  document.getElementById('login-page').classList.remove('hidden');
  showLogin();
}

function isLoggedIn() {
  return !!sessionStorage.getItem('evo_creds');
}

function getCurrentUser() {
  const u = sessionStorage.getItem('evo_user');
  return u ? JSON.parse(u) : null;
}

function getSessionId() {
  let sid = sessionStorage.getItem('evo_session');
  if (!sid) {
    sid = 'sess-' + Date.now() + '-' + Math.random().toString(36).slice(2, 8);
    sessionStorage.setItem('evo_session', sid);
  }
  return sid;
}
