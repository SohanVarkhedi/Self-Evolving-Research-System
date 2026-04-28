/**
 * EvoResearch Path Graph Visualization
 * Canvas-based interactive research path graph.
 */

let graphData = null;
let graphNodes = [];
let graphEdges = [];
let hoveredNode = null;
let draggedNode = null;
let offsetX = 0, offsetY = 0;

async function loadResearchPath() {
  try {
    const data = await Api.getResearchPath();
    graphData = data;
    drawGraph(data.graph);
    renderLearningPath(data.learning_path);
  } catch (e) {
    console.error('Failed to load research path:', e);
  }
}

function drawGraph(graph) {
  const canvas = document.getElementById('path-canvas');
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  const rect = canvas.parentElement.getBoundingClientRect();
  canvas.width = rect.width * window.devicePixelRatio;
  canvas.height = 450 * window.devicePixelRatio;
  canvas.style.width = rect.width + 'px';
  canvas.style.height = '450px';
  ctx.scale(window.devicePixelRatio, window.devicePixelRatio);

  const W = rect.width;
  const H = 450;

  if (!graph.nodes || graph.nodes.length === 0) {
    ctx.fillStyle = '#5a5a5a';
    ctx.font = '14px Inter, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('No research path data yet. Start searching to build your graph.', W / 2, H / 2);
    return;
  }

  // Layout nodes in a force-directed-like circle with some randomness
  const cx = W / 2;
  const cy = H / 2;
  const radius = Math.min(W, H) * 0.35;

  graphNodes = graph.nodes.map((node, i) => {
    const angle = (2 * Math.PI * i) / graph.nodes.length - Math.PI / 2;
    const jitter = (Math.random() - 0.5) * 40;
    return {
      ...node,
      x: cx + Math.cos(angle) * (radius + jitter),
      y: cy + Math.sin(angle) * (radius + jitter),
      radius: Math.max(node.size || 20, 16),
    };
  });

  graphEdges = graph.edges || [];

  // Animation loop
  function render() {
    ctx.clearRect(0, 0, W, H);

    // Draw edges
    graphEdges.forEach(edge => {
      const src = graphNodes.find(n => n.id === edge.source);
      const tgt = graphNodes.find(n => n.id === edge.target);
      if (!src || !tgt) return;

      const isHovered = hoveredNode && (hoveredNode.id === src.id || hoveredNode.id === tgt.id);

      ctx.beginPath();
      ctx.moveTo(src.x, src.y);
      ctx.lineTo(tgt.x, tgt.y);
      ctx.strokeStyle = isHovered ? 'rgba(200, 255, 0, 0.4)' : 'rgba(255, 255, 255, 0.06)';
      ctx.lineWidth = Math.max(1, Math.min(edge.weight, 4));
      ctx.stroke();

      // Arrow
      const angle = Math.atan2(tgt.y - src.y, tgt.x - src.x);
      const dist = Math.sqrt((tgt.x - src.x) ** 2 + (tgt.y - src.y) ** 2);
      const arrowDist = dist - (tgt.radius || 20) - 4;
      const ax = src.x + Math.cos(angle) * arrowDist;
      const ay = src.y + Math.sin(angle) * arrowDist;

      ctx.beginPath();
      ctx.moveTo(ax, ay);
      ctx.lineTo(ax - 8 * Math.cos(angle - 0.3), ay - 8 * Math.sin(angle - 0.3));
      ctx.moveTo(ax, ay);
      ctx.lineTo(ax - 8 * Math.cos(angle + 0.3), ay - 8 * Math.sin(angle + 0.3));
      ctx.strokeStyle = isHovered ? 'rgba(200, 255, 0, 0.5)' : 'rgba(255, 255, 255, 0.1)';
      ctx.lineWidth = 1.5;
      ctx.stroke();
    });

    // Draw nodes
    graphNodes.forEach(node => {
      const isHovered = hoveredNode && hoveredNode.id === node.id;
      const r = isHovered ? node.radius + 4 : node.radius;

      // Glow
      if (isHovered) {
        const glow = ctx.createRadialGradient(node.x, node.y, 0, node.x, node.y, r + 20);
        glow.addColorStop(0, 'rgba(200, 255, 0, 0.15)');
        glow.addColorStop(1, 'rgba(200, 255, 0, 0)');
        ctx.fillStyle = glow;
        ctx.fillRect(node.x - r - 20, node.y - r - 20, (r + 20) * 2, (r + 20) * 2);
      }

      // Node circle
      ctx.beginPath();
      ctx.arc(node.x, node.y, r, 0, Math.PI * 2);
      ctx.fillStyle = isHovered ? '#c8ff00' : '#1a1a1a';
      ctx.fill();
      ctx.strokeStyle = isHovered ? '#c8ff00' : 'rgba(200, 255, 0, 0.3)';
      ctx.lineWidth = isHovered ? 2.5 : 1.5;
      ctx.stroke();

      // Label
      ctx.font = `${isHovered ? '600' : '500'} ${isHovered ? 12 : 11}px Inter, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = isHovered ? '#050505' : '#fafafa';
      ctx.fillText(node.label, node.x, node.y);

      // Count
      if (node.count > 0) {
        ctx.font = '500 9px Inter, sans-serif';
        ctx.fillStyle = isHovered ? '#050505' : '#5a5a5a';
        ctx.fillText(`(${node.count})`, node.x, node.y + 14);
      }
    });

    requestAnimationFrame(render);
  }

  render();

  // Mouse interaction
  canvas.addEventListener('mousemove', (e) => {
    const rect = canvas.getBoundingClientRect();
    const mx = e.clientX - rect.left;
    const my = e.clientY - rect.top;

    if (draggedNode) {
      draggedNode.x = mx;
      draggedNode.y = my;
      return;
    }

    hoveredNode = null;
    graphNodes.forEach(node => {
      const dx = mx - node.x;
      const dy = my - node.y;
      if (Math.sqrt(dx * dx + dy * dy) < node.radius + 5) {
        hoveredNode = node;
        canvas.style.cursor = 'pointer';
      }
    });

    if (!hoveredNode) canvas.style.cursor = 'grab';
  });

  canvas.addEventListener('mousedown', (e) => {
    if (hoveredNode) {
      draggedNode = hoveredNode;
      canvas.style.cursor = 'grabbing';
    }
  });

  canvas.addEventListener('mouseup', () => {
    if (draggedNode) {
      draggedNode = null;
      canvas.style.cursor = hoveredNode ? 'pointer' : 'grab';
    }
  });

  canvas.addEventListener('dblclick', () => {
    if (hoveredNode) {
      navigateTo('search');
      quickSearch(hoveredNode.id);
    }
  });
}

function renderLearningPath(path) {
  const el = document.getElementById('learning-path-display');
  if (!path || path.length === 0) {
    el.innerHTML = '';
    return;
  }

  el.innerHTML = `
    <div style="margin-top:24px;">
      <h3 style="font-size:15px;font-weight:600;margin-bottom:16px;">📚 Suggested Learning Path</h3>
      <div class="learning-path-list">
        ${path.map((topic, i) => `
          <div class="path-step">
            <span class="step-num">${i + 1}</span>
            <span class="step-topic">${topic}</span>
            ${i < path.length - 1 ? '<span class="step-arrow">→</span>' : ''}
          </div>
        `).join('')}
      </div>
    </div>
  `;
}
