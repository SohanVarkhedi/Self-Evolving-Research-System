/**
 * EvoResearch Search Module
 * Handles search UI, result rendering, and answer display.
 */

let currentMode = 'auto';

function setMode(el) {
  document.querySelectorAll('.mode-pill').forEach(p => p.classList.remove('active'));
  el.classList.add('active');
  currentMode = el.dataset.mode;
}

async function performSearch() {
  const input = document.getElementById('search-input');
  const query = input.value.trim();
  if (!query) return;

  const resultsEl = document.getElementById('search-results');
  const loadingEl = document.getElementById('search-loading');
  const recsEl = document.getElementById('search-recs');

  // Show loading
  resultsEl.classList.add('hidden');
  loadingEl.classList.remove('hidden');
  recsEl.classList.add('hidden');

  // Disable button
  const btn = document.getElementById('search-btn');
  btn.disabled = true;
  btn.textContent = 'Searching...';

  try {
    const result = await Api.search(query, currentMode, getSessionId());
    renderResults(result);

    // Start behavior tracking for this result
    Tracker.startTracking(query);
  } catch (e) {
    resultsEl.innerHTML = `
      <div class="answer-card">
        <p style="color:var(--color-error)">Search failed: ${e.message}</p>
        <p class="text-muted mt-4">Make sure the backend server is running on http://localhost:8000</p>
      </div>
    `;
    resultsEl.classList.remove('hidden');
  } finally {
    loadingEl.classList.add('hidden');
    btn.disabled = false;
    btn.textContent = 'Research';
  }
}

function renderResults(result) {
  const el = document.getElementById('search-results');

  // Score badge class
  const scoreClass = (s) => s >= 0.65 ? 'high' : s >= 0.4 ? 'mid' : 'low';
  const gradeClass = (g) => {
    if (g.startsWith('A')) return 'high';
    if (g.startsWith('B')) return 'mid';
    return 'low';
  };

  // Render markdown answer
  const answerHtml = typeof marked !== 'undefined'
    ? marked.parse(result.answer)
    : result.answer.replace(/\n/g, '<br>');

  let html = `
    <div class="result-header">
      <div>
        <span style="font-size:12px;color:var(--text-tertiary);text-transform:uppercase;letter-spacing:1px;">
          ${result.intent} response
        </span>
      </div>
      <div class="result-meta">
        <span class="score-badge ${scoreClass(result.confidence_score)}">
          ◉ Confidence: ${(result.confidence_score * 100).toFixed(0)}%
        </span>
        <span class="score-badge ${scoreClass(result.relevance_score)}">
          ◎ Relevance: ${(result.relevance_score * 100).toFixed(0)}%
        </span>
        <span class="grade-badge score-badge ${gradeClass(result.quality_grade)}">
          ${result.quality_grade}
        </span>
      </div>
    </div>

    <div class="answer-card">
      <div class="answer-content">${answerHtml}</div>
    </div>
  `;

  // Sources
  if (result.sources && result.sources.length > 0) {
    html += `
      <div class="sources-section">
        <div class="sources-label">📚 Sources (${result.sources.length})</div>
        <div class="sources-grid">
          ${result.sources.map(s => `
            <div class="source-card" onclick="Tracker.recordClick('${s.id}')">
              <div class="source-title">${s.title}</div>
              <div class="source-snippet">${s.snippet}</div>
              <div class="source-score">Relevance: ${(s.relevance_score * 100).toFixed(0)}%</div>
            </div>
          `).join('')}
        </div>
      </div>
    `;
  }

  // Recommended topics inline
  if (result.recommended_topics && result.recommended_topics.length > 0) {
    html += `
      <div class="recommendations-panel mt-8">
        <div class="rec-subsection">
          <h3>Explore Next</h3>
          <div class="topic-cards">
            ${result.recommended_topics.map(t => `
              <div class="topic-card" onclick="quickSearch('${t}')">
                <div class="topic-name">${t}</div>
                <div class="topic-reason">Related to your search</div>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    `;
  }

  el.innerHTML = html;
  el.classList.remove('hidden');

  // Smooth scroll to results
  el.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function quickSearch(topic) {
  const input = document.getElementById('search-input');
  input.value = `Explain ${topic}`;
  performSearch();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

/** Load initial recommendations on search page */
async function loadSearchRecommendations() {
  try {
    const recs = await Api.getRecommendations();
    const el = document.getElementById('search-recs');

    if (!recs.next_topics || recs.next_topics.length === 0) {
      el.innerHTML = '';
      return;
    }

    el.innerHTML = `
      <div class="rec-subsection">
        <h3>Suggested Topics</h3>
        <div class="topic-cards">
          ${recs.next_topics.slice(0, 4).map(t => `
            <div class="topic-card" onclick="quickSearch('${t.topic}')">
              <div class="topic-name">${t.topic}</div>
              <div class="topic-reason">${t.reason}</div>
              <div class="topic-score">Score: ${t.score.toFixed(2)}</div>
            </div>
          `).join('')}
        </div>
      </div>
    `;
  } catch (e) {
    // Silent fail
  }
}
