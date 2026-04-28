/**
 * EvoResearch Recommendations Module
 * Renders the full recommendations page.
 */

async function loadRecommendations() {
  const el = document.getElementById('recs-content');

  try {
    const recs = await Api.getRecommendations();

    let html = '';

    // Next Topics
    if (recs.next_topics && recs.next_topics.length > 0) {
      html += `
        <div class="rec-subsection">
          <h3>🎯 Next Topics to Explore</h3>
          <div class="topic-cards">
            ${recs.next_topics.map(t => `
              <div class="topic-card" onclick="navigateTo('search'); quickSearch('${t.topic}')">
                <div class="topic-name">${t.topic}</div>
                <div class="topic-reason">${t.reason}</div>
                <div class="topic-score">Relevance: ${(t.score * 100).toFixed(0)}%</div>
              </div>
            `).join('')}
          </div>
        </div>
      `;
    }

    // Related Concepts
    if (recs.related_concepts && recs.related_concepts.length > 0) {
      html += `
        <div class="rec-subsection">
          <h3>🔗 Related Concepts</h3>
          <div class="concept-pills">
            ${recs.related_concepts.map(c => `
              <span class="concept-pill" onclick="navigateTo('search'); quickSearch('${c}')">${c}</span>
            `).join('')}
          </div>
        </div>
      `;
    }

    // Knowledge Gaps
    if (recs.knowledge_gaps && recs.knowledge_gaps.length > 0) {
      html += `
        <div class="rec-subsection">
          <h3>⚠️ Knowledge Gaps</h3>
          <p style="font-size:13px;color:var(--text-tertiary);margin-bottom:12px;">
            Important topics you haven't explored yet
          </p>
          <div class="gap-tags">
            ${recs.knowledge_gaps.map(g => `
              <span class="gap-tag" onclick="navigateTo('search'); quickSearch('${g}')">${g}</span>
            `).join('')}
          </div>
        </div>
      `;
    }

    el.innerHTML = html || '<div class="empty-state"><div class="empty-icon">💡</div><h3>No recommendations yet</h3><p>Start searching to get personalized suggestions</p></div>';

  } catch (e) {
    el.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon">⚠️</div>
        <h3>Failed to load recommendations</h3>
        <p>${e.message}</p>
      </div>
    `;
  }
}
