/**
 * EvoResearch Analytics Module
 * Renders analytics dashboard with Chart.js charts.
 */

let engagementChart = null;
let volumeChart = null;

async function loadAnalytics() {
  try {
    const data = await Api.getAnalytics();
    renderStats(data);
    renderEngagementChart(data.engagement_trend);
    renderVolumeChart(data.engagement_trend);
    renderInterests(data.top_interests);
    renderHeatmap(data.activity_heatmap);
  } catch (e) {
    document.getElementById('stats-grid').innerHTML = `
      <div class="stat-card" style="grid-column:1/-1;">
        <p style="color:var(--color-error)">Failed to load analytics: ${e.message}</p>
      </div>
    `;
  }
}

function renderStats(data) {
  const el = document.getElementById('stats-grid');
  el.innerHTML = `
    <div class="stat-card">
      <div class="stat-label">Total Queries</div>
      <div class="stat-value">${data.total_queries}</div>
    </div>
    <div class="stat-card">
      <div class="stat-label">Avg Engagement</div>
      <div class="stat-value accent">${(data.avg_engagement * 100).toFixed(0)}%</div>
    </div>
    <div class="stat-card">
      <div class="stat-label">Total Time</div>
      <div class="stat-value">${formatTime(data.total_time_spent)}</div>
    </div>
    <div class="stat-card">
      <div class="stat-label">Topics Explored</div>
      <div class="stat-value">${data.top_interests.length}</div>
    </div>
  `;
}

function renderEngagementChart(trend) {
  const ctx = document.getElementById('engagement-chart');
  if (!ctx) return;

  if (engagementChart) engagementChart.destroy();

  const labels = trend.map(d => {
    const date = new Date(d.date);
    return date.toLocaleDateString('en', { month: 'short', day: 'numeric' });
  });

  engagementChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Engagement',
        data: trend.map(d => (d.avg_engagement * 100).toFixed(1)),
        borderColor: '#c8ff00',
        backgroundColor: 'rgba(200, 255, 0, 0.05)',
        fill: true,
        tension: 0.4,
        pointRadius: 4,
        pointHoverRadius: 7,
        pointBackgroundColor: '#c8ff00',
        pointBorderColor: '#050505',
        pointBorderWidth: 2,
        borderWidth: 2,
      }],
    },
    options: chartOptions('Engagement %'),
  });
}

function renderVolumeChart(trend) {
  const ctx = document.getElementById('volume-chart');
  if (!ctx) return;

  if (volumeChart) volumeChart.destroy();

  const labels = trend.map(d => {
    const date = new Date(d.date);
    return date.toLocaleDateString('en', { month: 'short', day: 'numeric' });
  });

  volumeChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Queries',
        data: trend.map(d => d.query_count),
        backgroundColor: 'rgba(200, 255, 0, 0.3)',
        borderColor: '#c8ff00',
        borderWidth: 1,
        borderRadius: 4,
      }],
    },
    options: chartOptions('Queries'),
  });
}

function renderInterests(interests) {
  const el = document.getElementById('interests-viz');
  if (!interests || interests.length === 0) {
    el.innerHTML = '<p class="text-muted">No interaction data yet</p>';
    return;
  }

  const maxCount = Math.max(...interests.map(i => i.count), 1);

  el.innerHTML = interests.map(i => {
    const pct = (i.count / maxCount * 100).toFixed(0);
    return `
      <div class="interest-bar">
        <span class="bar-label">${i.topic}</span>
        <div class="bar-track">
          <div class="bar-fill" style="width:${pct}%"></div>
        </div>
        <span class="bar-value">${i.count}</span>
      </div>
    `;
  }).join('');
}

function renderHeatmap(heatmapData) {
  const el = document.getElementById('heatmap-container');
  if (!heatmapData || heatmapData.length === 0) {
    el.innerHTML = '<p class="text-muted">No activity data yet</p>';
    return;
  }

  const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  const hours = Array.from({ length: 24 }, (_, i) => i);

  // Build lookup
  const lookup = {};
  let maxCount = 1;
  heatmapData.forEach(d => {
    const key = `${d.day}-${d.hour}`;
    lookup[key] = d.count;
    maxCount = Math.max(maxCount, d.count);
  });

  let html = '<div class="heatmap-grid">';

  // Header row
  html += '<div></div>';
  hours.forEach(h => {
    if (h % 3 === 0) {
      html += `<div class="heatmap-label" style="justify-content:center;font-size:9px;">${h}</div>`;
    } else {
      html += '<div></div>';
    }
  });

  // Data rows
  days.forEach(day => {
    html += `<div class="heatmap-label">${day}</div>`;
    hours.forEach(h => {
      const count = lookup[`${day}-${h}`] || 0;
      const intensity = count / maxCount;
      const bg = count > 0
        ? `rgba(200, 255, 0, ${0.1 + intensity * 0.7})`
        : 'rgba(255,255,255,0.02)';
      html += `<div class="heatmap-cell" style="background:${bg}" title="${day} ${h}:00 - ${count} queries"></div>`;
    });
  });

  html += '</div>';
  el.innerHTML = html;
}

function chartOptions(yLabel) {
  return {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
    },
    scales: {
      x: {
        grid: { color: 'rgba(255,255,255,0.04)' },
        ticks: { color: '#5a5a5a', font: { size: 11 } },
      },
      y: {
        grid: { color: 'rgba(255,255,255,0.04)' },
        ticks: { color: '#5a5a5a', font: { size: 11 } },
        title: {
          display: true,
          text: yLabel,
          color: '#5a5a5a',
          font: { size: 11 },
        },
      },
    },
  };
}

function formatTime(seconds) {
  if (seconds < 60) return `${seconds.toFixed(0)}s`;
  if (seconds < 3600) return `${(seconds / 60).toFixed(0)}m`;
  return `${(seconds / 3600).toFixed(1)}h`;
}
