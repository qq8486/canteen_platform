// 前端逻辑：数据加载、推荐、下单、排队预测折线图
const api = (path, opts) => fetch(path, opts).then(r => {
  if (!r.ok) return r.json().then(e => Promise.reject(e));
  return r.json();
});

const state = { students: [], canteens: [], dishes: [], studentId: null, canteenId: 1 };

function toast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.add('show');
  setTimeout(() => el.classList.remove('show'), 1800);
}

async function loadBasics() {
  [state.students, state.canteens, state.dishes] = await Promise.all([
    api('/api/students'), api('/api/canteens'), api('/api/dishes')
  ]);

  const sel = document.getElementById('student-select');
  sel.innerHTML = state.students
    .map(s => `<option value="${s.id}">${s.name}（${s.preferences || '无偏好'}）</option>`)
    .join('');
  state.studentId = state.students[0]?.id;
  sel.onchange = () => { state.studentId = Number(sel.value); loadRecommendations(); };

  const tabs = document.getElementById('canteen-tabs');
  tabs.innerHTML = state.canteens
    .map(c => `<button data-id="${c.id}">${c.name}</button>`).join('');
  tabs.querySelectorAll('button').forEach(btn => {
    btn.onclick = () => {
      state.canteenId = Number(btn.dataset.id);
      markTab();
      loadQueue();
    };
  });
  markTab();

  renderDishTable();
  await loadRecommendations();
  await loadQueue();
}

function markTab() {
  document.querySelectorAll('#canteen-tabs button').forEach(b => {
    b.classList.toggle('active', Number(b.dataset.id) === state.canteenId);
  });
}

async function loadRecommendations() {
  const box = document.getElementById('rec-list');
  box.innerHTML = '<li>加载中…</li>';
  try {
    const data = await api(`/api/recommendations/${state.studentId}?top_k=5`);
    box.innerHTML = data.items.map(it => `
      <li>
        <div>
          <span class="name">${it.name}</span>
          <span class="badge">${it.reason}</span>
          <div class="meta">${it.canteen} · ¥${it.price} · 评分 ${it.rating} · 得分 ${it.score}</div>
        </div>
        <button class="btn" data-dish="${it.dish_id}">下单</button>
      </li>`).join('');
    box.querySelectorAll('.btn').forEach(b => {
      b.onclick = () => order(Number(b.dataset.dish));
    });
  } catch (e) {
    box.innerHTML = `<li>加载失败：${e.detail || e}</li>`;
  }
}

async function order(dishId) {
  try {
    await api('/api/orders', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ student_id: state.studentId, dish_id: dishId })
    });
    toast('下单成功，已计入热度');
    state.dishes = await api('/api/dishes');
    renderDishTable();
  } catch (e) {
    toast('下单失败：' + (e.detail || e));
  }
}

function renderDishTable() {
  const tbody = document.querySelector('#dish-table tbody');
  tbody.innerHTML = state.dishes.map(d => `
    <tr>
      <td>${d.name}</td>
      <td>${d.canteen}</td>
      <td>${d.category}</td>
      <td>¥${d.price}</td>
      <td>${d.tags}</td>
      <td>${d.rating}</td>
      <td><button class="btn" data-dish="${d.id}">下单</button></td>
    </tr>`).join('');
  tbody.querySelectorAll('.btn').forEach(b => {
    b.onclick = () => order(Number(b.dataset.dish));
  });
}

async function loadQueue() {
  const summary = document.getElementById('queue-summary');
  try {
    const [now, fc] = await Promise.all([
      api(`/api/queue/${state.canteenId}`),
      api(`/api/queue/${state.canteenId}/forecast?horizon=30`)
    ]);
    summary.innerHTML = `当前排队 <span class="big">${now.queue_len}</span> 人，
      预计等待 <b>${now.wait_min}</b> 分钟（数据时间 ${now.ts}）`;
    drawChart(fc.points);
  } catch (e) {
    summary.textContent = '暂无排队数据';
    drawChart([]);
  }
}

function drawChart(points) {
  const c = document.getElementById('queue-chart');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height, pad = 44;
  ctx.clearRect(0, 0, W, H);

  ctx.strokeStyle = '#e5e7eb';
  ctx.lineWidth = 1;
  for (let i = 0; i <= 4; i++) {
    const y = pad + (H - 2 * pad) * i / 4;
    ctx.beginPath(); ctx.moveTo(pad, y); ctx.lineTo(W - 12, y); ctx.stroke();
  }
  if (!points.length) { ctx.fillStyle = '#9ca3af'; ctx.fillText('无预测数据', pad, pad); return; }

  const maxQ = Math.max(...points.map(p => p.predicted_queue), 1);
  const stepX = (W - pad - 16) / Math.max(points.length - 1, 1);
  const toY = q => H - pad - (q / maxQ) * (H - 2 * pad);

  ctx.strokeStyle = '#2563eb';
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  points.forEach((p, i) => {
    const x = pad + i * stepX, y = toY(p.predicted_queue);
    i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
  });
  ctx.stroke();

  ctx.fillStyle = '#2563eb';
  points.forEach((p, i) => {
    const x = pad + i * stepX, y = toY(p.predicted_queue);
    ctx.beginPath(); ctx.arc(x, y, 3, 0, Math.PI * 2); ctx.fill();
  });

  ctx.fillStyle = '#6b7280';
  ctx.font = '11px sans-serif';
  points.forEach((p, i) => {
    if (i % 1 === 0) ctx.fillText(p.time, pad + i * stepX - 12, H - pad + 18);
  });
  ctx.fillText(`${maxQ}人`, 6, pad + 4);
  ctx.fillText('0', 24, H - pad + 4);
}

loadBasics();
