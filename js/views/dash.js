import { $, esc, state, isBoss, can, localToday, projLink, tagLink, homeLink, skelCards, say, IS_NODE_API, API_URL } from '../store.js';
import { safeCsvCell, sanitizeXlsxWorksheet } from '../core.js';
import { run, askLogin } from '../api.js';
import { enhanceSelect, syncSelect } from '../ui.js';

export const dashState = {
  data: null,
  proj: 'ALL',
  diffType: 'ALL',
  diffExpand: false,
  rackOnlyTodo: false,
  rackProj: 'ALL',
  rackExpand: false,
  timer: null
};

function loadXlsx() {
  return new Promise((ok, no) => {
    if (window.XLSX) return ok(window.XLSX);
    const s = document.createElement('script');
    s.src = './js/vendor/xlsx.full.min.js';
    s.onload = () => ok(window.XLSX);
    s.onerror = () => no(new Error('Không tải được thư viện Excel (cần mạng lần đầu).'));
    document.head.appendChild(s);
  });
}

async function exportExcel(rows) {
  const fname = 'chenh-lech-' + (dashState.proj === 'ALL' ? '' : dashState.proj + '-') + localToday();
  const headers = ['Dự án', 'Mã SP', 'Tên sản phẩm', 'Vị trí', 'SUM chốt', 'Đã đếm', 'Chênh lệch', 'Trạng thái', 'Trạng thái duyệt'];
  const aoa = [headers].concat(rows.map(r => [
    String(r.proj ?? ''), String(r.code ?? ''), String(r.desc ?? ''), String(r.loc ?? ''),
    Number(r.sys) || 0, Number(r.counted) || 0, Number(r.variance) || 0, String(r.status ?? ''), String(r.approvalStatus ?? '')
  ]));
  try {
    const XLSX = await loadXlsx();
    const ws = sanitizeXlsxWorksheet(XLSX.utils.aoa_to_sheet(aoa));
    ws['!cols'] = [{ wch: 10 }, { wch: 14 }, { wch: 38 }, { wch: 14 }, { wch: 12 }, { wch: 12 }, { wch: 12 }, { wch: 15 }, { wch: 20 }];
    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, ws, 'ChenhLech');
    XLSX.writeFile(wb, fname + '.xlsx');
  } catch (e) {
    // Fallback CSV nếu đang mất mạng hoàn toàn chưa cache XLSX — chống Formula Injection
    const q = v => '"' + safeCsvCell(v).replace(/"/g, '""') + '"';
    const csv = '\ufeff' + aoa.map(r => r.map(q).join(',')).join('\r\n');
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' }));
    a.download = fname + '.csv';
    a.click();
    say('Đang offline, đã xuất tạm file CSV.', 'info');
  }
}

function donutSvg(g) {
  const sum7 = (g.OK || 0) + (g.AUTO_OK || 0) + (g.POS || 0) + (g.NEG || 0) + (g.PARTIAL || 0) + (g.NOSYS || 0) + (g.NONE || 0);
  const untagged = Math.max(0, (g.total || 0) - sum7);
  const segs = [
    { k: 'OK', lbl: 'Khớp (OK)', v: g.OK || 0, c: '#1a7f45' },
    { k: 'AUTO_OK', lbl: 'Lệch trong ngưỡng', v: g.AUTO_OK || 0, c: '#10b981' },
    { k: 'POS', lbl: 'Lệch dương (+)', v: g.POS || 0, c: '#0b6bcb' },
    { k: 'NEG', lbl: 'Lệch âm (-)', v: g.NEG || 0, c: '#c62828' },
    { k: 'PARTIAL', lbl: 'Đang đếm dở', v: g.PARTIAL || 0, c: '#eab308' },
    { k: 'NOSYS', lbl: 'Thiếu SL HT', v: g.NOSYS || 0, c: '#8b5cf6' },
    { k: 'NONE', lbl: 'Chưa kiểm', v: g.NONE || 0, c: '#94a3b8' },
    { k: 'UNTAGGED', lbl: 'Chưa có thẻ', v: untagged, c: '#e2e8f0' }
  ];
  const tot = Math.max(1, segs.reduce((s, x) => s + x.v, 0));
  const done = (g.OK || 0) + (g.POS || 0) + (g.NEG || 0) + (g.NOSYS || 0);
  const okPct = done ? Math.round((g.OK || 0) * 100 / done) : 0;
  const R = 44, C = 2 * Math.PI * R;
  let off = 0;
  const arcs = segs.filter(x => x.v > 0).map(x => {
    const len = (x.v / tot) * C;
    const el = `<circle cx="60" cy="60" r="${R}" fill="none" stroke="${x.c}" stroke-width="16" stroke-dasharray="${len.toFixed(2)} ${C.toFixed(2)}" stroke-dashoffset="${(-off).toFixed(2)}" transform="rotate(-90 60 60)"/>`;
    off += len;
    return el;
  }).join('');
  const leg = segs.filter(x => x.v > 0 || ['OK', 'POS', 'NEG', 'NONE'].includes(x.k)).map(x => {
    const pct = Math.round(x.v * 100 / tot);
    return `<div class="leg-row"><span class="leg-l"><i class="leg-dot" style="background:${x.c}"></i>${x.lbl}</span><span class="leg-v">${x.v} <span class="hint">(${pct}%)</span></span></div>`;
  }).join('');
  return `<div class="donut-wrap">
    <svg class="donut-svg" viewBox="0 0 120 120">
      <circle cx="60" cy="60" r="${R}" fill="none" stroke="#e2e8f0" stroke-width="16"/>${arcs}
      <text x="60" y="56" text-anchor="middle" font-size="20" font-weight="700" fill="#1d2733">${okPct}%</text>
      <text x="60" y="72" text-anchor="middle" font-size="10" fill="#6b7785">khớp / chốt</text>
    </svg>
    <div class="donut-leg">${leg}</div>
  </div>`;
}

function renderRackHeatmap(racks) {
  let list = racks || [];
  const activeProj = dashState.proj !== 'ALL' ? dashState.proj : dashState.rackProj;
  if (activeProj !== 'ALL' && list.some(r => r.proj)) list = list.filter(r => r.proj === activeProj);
  if (dashState.rackOnlyTodo) list = list.filter(r => r.counted < r.assigned || r.needs2 > 0);
  if (!list.length) return `<div class="hint">${dashState.rackOnlyTodo ? 'Tất cả các dãy kệ đã đếm xong!' : 'Chưa có dữ liệu dãy kệ.'}</div>`;
  const sorted = list.slice().sort((a, b) => {
    const aDone = a.counted >= a.assigned && !a.needs2 ? 1 : 0;
    const bDone = b.counted >= b.assigned && !b.needs2 ? 1 : 0;
    if (aDone !== bDone) return aDone - bDone;
    return a.rack.localeCompare(b.rack, undefined, { numeric: true });
  });
  const LIMIT = 8;
  const visible = dashState.rackExpand ? sorted : sorted.slice(0, LIMIT);
  const showProjTag = activeProj === 'ALL' && sorted.some(r => r.proj);
  const grid = `<div class="rack-grid">${visible.map(r => {
    const pct = r.assigned ? Math.round(r.counted * 100 / r.assigned) : 0;
    const done = pct >= 100;
    const noVt = r.rack === '(chưa có vị trí)';
    const cls = noVt ? 'novt' : (done ? 'done' : r.counted > 0 ? 'prog' : '');
    const w2 = r.needs2 ? ' warn2' : '';
    const label = noVt ? 'Không VT' : r.rack;
    const badge = r.needs2 ? `<span style="color:var(--warn);font-size:11px" title="Cần đếm lần 2">⚠${r.needs2}</span>` : (done ? '<span style="color:var(--ok)">✓</span>' : '');
    const goProj = r.proj || (dashState.proj !== 'ALL' ? dashState.proj : 'ALL');
    return `<div class="rack-tile ${cls}${w2}" data-rack="${esc(r.rack)}" data-rproj="${esc(goProj)}" title="Dãy ${esc(r.rack)}${r.proj ? ' (' + r.proj + ')' : ''}: ${r.counted}/${r.assigned} (${pct}%)${r.needs2 ? ' · ' + r.needs2 + ' cần đếm lần 2' : ''} — Bấm để xem thẻ">
      ${showProjTag ? `<div class="rack-proj">${esc(r.proj || '')}</div>` : ''}
      <div class="rack-top"><span class="rack-name">${esc(label)}</span>${badge}</div>
      <div class="rack-sub"><span>${r.counted}/${r.assigned}</span><span style="font-weight:600;color:${done ? 'var(--ok)' : 'var(--brand)'}">${pct}%</span></div>
      <div class="rack-bar"><i style="width:${pct}%"></i></div>
    </div>`;
  }).join('')}</div>`;
  const toggleBtn = sorted.length > LIMIT
    ? `<button type="button" id="btnRackToggle" class="rack-toggle">${dashState.rackExpand ? 'Thu gọn ▴' : `Xem tất cả ${sorted.length} dãy ▾`}</button>`
    : '';
  return grid + toggleBtn;
}

function renderVCols(days) {
  if (!days || !days.length) return '<div class="hint">Chưa có dữ liệu 14 ngày gần đây.</div>';
  const max = Math.max(1, ...days.map(x => x.n));
  return `<div class="vbars">${days.map(x => {
    const h = Math.max(4, Math.round(x.n * 82 / max));
    return `<div class="vb-col" title="${esc(x.d)}: ${x.n} lượt"><div class="vb-num">${x.n}</div><div class="vb-bar" style="height:${h}px"></div><div class="vb-lbl">${esc(x.d.slice(5))}</div></div>`;
  }).join('')}</div>`;
}

function renderUsers(users) {
  if (!users || !users.length) return '<div class="hint">Chưa có dữ liệu người đếm.</div>';
  const max = Math.max(1, ...users.map(x => x.n)), sum = Math.max(1, users.reduce((s, x) => s + x.n, 0));
  return users.map(x => {
    const w = Math.round(x.n * 100 / max), p = Math.round(x.n * 100 / sum);
    return `<div class="u-row"><span class="u-name" title="${esc(x.u)}">${esc(x.u)}</span><span class="u-track"><i style="width:${w}%"></i></span><span class="u-val">${x.n} (${p}%)</span></div>`;
  }).join('');
}

function filteredDiffs(d) {
  let list = d.diffs || [];
  if (dashState.proj !== 'ALL') list = list.filter(x => x.proj === dashState.proj);
  if (dashState.diffType === 'NEG') list = list.filter(x => x.variance < 0);
  if (dashState.diffType === 'POS') list = list.filter(x => x.variance > 0);
  return list.slice().sort((a, b) => Math.abs(b.variance) - Math.abs(a.variance));
}

function renderDiffs(d) {
  const all = filteredDiffs(d);
  const LIMIT = 5;
  const top = dashState.diffExpand ? all.slice(0, 50) : all.slice(0, LIMIT);
  const maxTop = Math.max(1, ...top.map(x => Math.abs(x.variance)));
  const body = top.length ? top.map(x => {
    const w = Math.round(Math.abs(x.variance) * 100 / maxTop), neg = x.variance < 0;
    return `<div class="diff-item" data-dcode="${esc(x.code)}" data-dproj="${esc(x.proj)}" title="Bấm để mở danh sách thẻ mã ${esc(x.code)}">
      <div class="diff-top"><div><b>${esc(x.code)}</b> <span class="hint">· ${esc(x.proj)} · ${esc(x.loc)}</span></div><span class="vb ${neg ? 'neg' : 'pos'}">${neg ? '' : '+'}${x.variance} →</span></div>
      <div class="diff-meta"><span>${esc(x.desc)}</span><span>HT: <b>${x.sys}</b> → TT: <b>${x.counted}</b></span></div>
      <div class="diff-bar"><i class="${neg ? 'r' : ''}" style="width:${w}%"></i></div>
    </div>`;
  }).join('') : '<div class="hint" style="padding:8px 0">Không có nhóm lệch theo bộ lọc hiện tại.</div>';
  const toggleBtn = all.length > LIMIT
    ? `<button type="button" id="btnDiffToggle" class="rack-toggle">${dashState.diffExpand ? 'Thu gọn (Top 5) ▴' : `Xem thêm (${all.length - LIMIT} nhóm nữa) ▾`}</button>`
    : '';
  return { body: body + toggleBtn, count: all.length, list: all };
}

function openDashModal(title, list, fallback) {
  $('dmTitle').textContent = title;
  if (!list) $('dmBody').innerHTML = `<div class="hint">${fallback}</div>`;
  else if (!list.length) $('dmBody').innerHTML = '<div class="hint">Không có thẻ nào.</div>';
  else $('dmBody').innerHTML = `<table>${list.map(x => `<tr class="pick" data-go="${esc(tagLink(x.tag_id, x.proj))}"><td><b>${esc(x.tag_id)}</b><div class="hint">${esc(x.proj || '')} · ${esc(x.location || '(trống)')}</div></td><td><b>${esc(x.item_code || '')}</b><div class="hint">${esc(x.item_name || '')}</div></td><td class="num">${esc(x.qty_counted != null ? x.qty_counted : '')}</td></tr>`).join('')}</table>`;
  $('dmBody').querySelectorAll('tr[data-go]').forEach(tr => {
    tr.onclick = () => { $('dashModal').style.display = 'none'; state.navigate(tr.dataset.go); };
  });
  $('dashModal').style.display = 'flex';
}

export function renderDash() {
  if (!dashState.data) return;
  const d = dashState.data, g = d.groups;
  const cntPct = d.assigned ? Math.round(d.counted * 1000 / d.assigned) / 10 : 0;
  const settled = (g.OK || 0) + (g.AUTO_OK || 0) + (g.POS || 0) + (g.NEG || 0) + (g.NOSYS || 0);
  const okTotal = (g.OK || 0) + (g.AUTO_OK || 0);
  const okPct = g.total ? Math.round(okTotal * 100 / Math.max(1, settled)) : 0;
  const df = renderDiffs(d);
  const projBars = d.projects.map(p => {
    const pct = p.assigned ? Math.round(p.counted * 100 / p.assigned) : 0;
    return `<div class="u-row" style="cursor:pointer" data-proj="${projLink(p.code)}">
      <span class="u-name" title="${esc(p.label)}"><b>${esc(p.label)}</b></span>
      <span class="u-track"><i style="width:${pct}%;background:var(--ok)"></i></span>
      <span class="u-val">${p.counted}/${p.assigned} (${pct}%)</span>
    </div>`;
  }).join('') || '<div class="hint">Chưa có dự án.</div>';

  const showProjCard = dashState.proj === 'ALL' && d.projects.length > 1;
  $('dash').innerHTML = `
    <div class="kpi-grid">
      <div class="kpi-card"><div class="kl">Tiến độ thẻ</div><b>${d.counted}/${d.assigned}</b><div class="ks">${cntPct}% thẻ đã đếm</div><div class="kb"><i style="width:${cntPct}%"></i></div></div>
      <div class="kpi-card"><div class="kl">Nhóm khớp (OK)</div><b>${okPct}%</b><div class="ks">${g.OK || 0}/${settled} nhóm đã chốt</div><div class="kb"><i style="width:${okPct}%"></i></div></div>
      <div class="kpi-card">
        <div class="kl">Chênh lệch (bấm để lọc)</div>
        <div class="kpi-split">
          <div class="kpi-half" id="kpiNeg"><b style="color:var(--bad)">${d.sumNeg}</b><span>${g.NEG || 0} thiếu</span></div>
          <div class="kpi-half" id="kpiPos"><b style="color:#1e40af">+${d.sumPos}</b><span>${g.POS || 0} thừa</span></div>
        </div>
      </div>
      <div class="kpi-card">
        <div class="kl">Cần xử lý (bấm xem)</div>
        <div class="kpi-split">
          <div class="kpi-half" id="kpiN2"><b style="color:${d.needs2 ? 'var(--warn)' : 'var(--ink)'}">${d.needs2}</b><span>đếm lần 2</span></div>
          <div class="kpi-half" id="kpiWarn"><b style="color:${d.warn ? 'var(--warn)' : 'var(--ink)'}">${d.warn}</b><span>invent đổi</span></div>
        </div>
      </div>
    </div>
    <div class="bento">
      <div class="card span-5"><div class="card-h"><b>Trạng thái nhóm (${g.total})</b></div>${donutSvg(g)}</div>
      <div class="card span-7">${showProjCard ? `<div class="card-h"><b>Tiến độ theo dự án</b></div>${projBars}` : ''}<div class="card-h" style="${showProjCard ? 'margin-top:14px' : ''}"><b>Lượt nhập theo ngày (14 ngày)</b></div>${renderVCols(d.days)}</div>
      <div class="card span-7">
        <div class="card-h">
          <b>Bản đồ dãy kệ (${(d.racks || []).filter(r => dashState.proj === 'ALL' || !r.proj || r.proj === dashState.proj).length})</b>
          <div class="pill-row">
            ${(dashState.proj === 'ALL' && (d.racks || []).some(r => r.proj)) ? ['ALL', ...d.projects.map(p => p.code)].map(c => `<button type="button" class="pill-btn ${dashState.rackProj === c ? 'on' : ''}" data-rp="${esc(c)}">${c === 'ALL' ? 'Tất cả' : esc(c)}</button>`).join('') + '<span class="pill-sep"></span>' : ''}
            <button type="button" class="pill-btn ${dashState.rackOnlyTodo ? 'warn-on' : ''}" id="btnRackTodo">${dashState.rackOnlyTodo ? '✓ Chỉ chưa xong' : 'Chỉ chưa xong'}</button>
          </div>
        </div>
        ${renderRackHeatmap(d.racks)}
      </div>
      <div class="card span-5"><div class="card-h"><b>Năng suất người đếm (14 ngày)</b></div>${renderUsers(d.users)}</div>
      <div class="card span-12" id="diffCard">
        <div class="card-h">
          <b>Top nhóm lệch lớn nhất (${df.count})</b>
          <div class="pill-row">
            <button type="button" class="pill-btn ${dashState.diffType === 'ALL' ? 'on' : ''}" data-dt="ALL">Tất cả</button>
            <button type="button" class="pill-btn ${dashState.diffType === 'NEG' ? 'on' : ''}" data-dt="NEG">Chỉ thiếu (-)</button>
            <button type="button" class="pill-btn ${dashState.diffType === 'POS' ? 'on' : ''}" data-dt="POS">Chỉ thừa (+)</button>
          </div>
        </div>
        ${df.body}
        <button id="btnCsv" type="button" style="margin-top:10px;width:100%">📥 Xuất Excel danh sách lệch (${df.count})</button>
      </div>
    </div>
    <div class="hint" style="margin-top:10px;text-align:right">
      Kỳ ${esc(d.periodCode || '-')} (${esc(d.periodStatus || 'Mở')}) · Thời gian thực: ${esc(d.updated)}${d.fromCache ? ' (từ cache 45s)' : ''} · Tự làm mới mỗi 60 giây
      ${d.pendingApproval ? ` · <span style="color:var(--warn)">Chờ duyệt: ${esc(d.pendingApproval)} thẻ</span>` : ''}
      ${d.outInvent ? ` · <span style="color:var(--warn)">Ngoài invent: ${esc(d.outInvent)} thẻ</span>` : ''}
      ${d.unknownManualEdits ? ` · <span style="color:var(--bad)">Sửa tay chưa rõ email: ${esc(d.unknownManualEdits)}</span>` : ''}
      ${(d.dupTagIds && d.dupTagIds.length) ? ` · <span style="color:var(--bad)">⚠ Trùng mã thẻ (${d.dupTagIds.length}): ${esc(d.dupTagIds.slice(0, 5).join(', '))}${d.dupTagIds.length > 5 ? '...' : ''}</span>` : ''}
    </div>`;

  $('btnCsv').onclick = async () => {
    let list = df.list;
    if (d.diffsTruncated) {
      try {
        say('Đang tải đầy đủ danh sách lệch để xuất Excel...', 'info');
        const full = await run('getDashboardDiffs', dashState.proj);
        list = dashState.diffType === 'NEG' ? full.filter(x => x.variance < 0)
          : dashState.diffType === 'POS' ? full.filter(x => x.variance > 0) : full;
      } catch (e) { return say(e.message || 'Lỗi tải danh sách lệch.', 'err'); }
    }
    exportExcel(list);
  };
  $('kpiNeg').onclick = () => { dashState.diffType = 'NEG'; renderDash(); $('diffCard').scrollIntoView({ behavior: 'smooth' }); };
  $('kpiPos').onclick = () => { dashState.diffType = 'POS'; renderDash(); $('diffCard').scrollIntoView({ behavior: 'smooth' }); };
  $('kpiN2').onclick = () => openDashModal(`Thẻ cần đếm lần 2 (${d.needs2})`, d.needs2List, `Có ${d.needs2} thẻ cần đếm lần 2. Cập nhật backend getDashboard() để xem danh sách trực tiếp tại đây, hoặc vào <a href="${projLink('ALL')}">Tất cả dự án</a> → lọc "Đếm lần 2".`);
  $('kpiWarn').onclick = () => openDashModal(`Cảnh báo Invent đổi (${d.warn})`, d.warnList, `Có ${d.warn} thẻ cảnh báo. Cập nhật backend getDashboard() để xem danh sách trực tiếp tại đây.`);
  document.querySelectorAll('[data-dt]').forEach(b => { b.onclick = () => { dashState.diffType = b.dataset.dt; renderDash(); }; });
  const rTodo = $('btnRackTodo');
  if (rTodo) rTodo.onclick = () => { dashState.rackOnlyTodo = !dashState.rackOnlyTodo; renderDash(); };
  document.querySelectorAll('[data-rp]').forEach(b => { b.onclick = () => { dashState.rackProj = b.dataset.rp; dashState.rackExpand = false; renderDash(); }; });
  const rTog = $('btnRackToggle');
  if (rTog) rTog.onclick = () => { dashState.rackExpand = !dashState.rackExpand; renderDash(); };
  const dTog = $('btnDiffToggle');
  if (dTog) dTog.onclick = () => { dashState.diffExpand = !dashState.diffExpand; renderDash(); };
  $('dash').querySelectorAll('[data-dcode]').forEach(el => {
    el.onclick = () => {
      state.presetQ = el.dataset.dcode;
      state.navigate(projLink(el.dataset.dproj || 'ALL'));
    };
  });
  $('dash').querySelectorAll('[data-proj]').forEach(el => { el.onclick = () => state.navigate(el.dataset.proj); });
  $('dash').querySelectorAll('[data-rack]').forEach(el => {
    el.onclick = () => {
      state.presetQ = el.dataset.rack === '(chưa có vị trí)' ? '' : el.dataset.rack;
      state.navigate(projLink(el.dataset.rproj || 'ALL'));
    };
  });
}

export async function loadDash(silent, forceRefresh = false) {
  const btn = $('btnDashRefresh'), lbl = btn ? btn.querySelector('span') : null;
  if (btn) { btn.classList.add('loading'); btn.disabled = true; if (lbl) lbl.textContent = 'Đang tải...'; }
  if (!silent && !dashState.data) $('dash').innerHTML = `<div class="kpi-grid">${skelCards(6)}</div>`;
  try {
    dashState.data = await run('getDashboard', dashState.proj, !!forceRefresh);
    const sel = $('dashProj');
    if (dashState.data.projects && dashState.data.projects.length > 1) {
      const curV = dashState.proj;
      sel.innerHTML = '<option value="ALL">Tất cả dự án</option>' + dashState.data.projects.map(p => `<option value="${esc(p.code)}">${esc(p.label)} (${esc(p.code)})</option>`).join('');
      sel.value = curV; sel.style.display = ''; enhanceSelect('dashProj'); syncSelect('dashProj');
    }
    renderDash();
  } catch (e) {
    if (!silent) { $('dash').innerHTML = ''; say(e.message || e, 'err'); }
  } finally {
    if (btn) { btn.classList.remove('loading'); btn.disabled = false; if (lbl) lbl.textContent = 'Làm mới ngay'; }
  }
}

export async function initDash() {
  document.querySelector('.wrap').classList.add('wide');
  $('title').textContent = 'Tổng quan';
  $('chip').style.display = 'none';
  $('dashView').style.display = '';
  $('dashBack').href = homeLink();
  if (!isBoss()) await askLogin();
  if (!can('view_dashboard')) { $('dash').innerHTML = '<div class="card hint">Chỉ tài khoản Giám sát hoặc Quản trị được xem trang này.</div>'; return; }
  await loadDash(false);
  if (dashState.timer) clearInterval(dashState.timer);
  dashState.timer = setInterval(() => { if (document.visibilityState === 'visible' && state.isDash) loadDash(true); }, 60000);
  if (IS_NODE_API && !dashState.sse) {
    try {
      const evUrl = API_URL.replace(/\/exec$/, '/events');
      dashState.sse = new EventSource(evUrl);
      dashState.sse.onmessage = ev => {
        try {
          const msg = JSON.parse(ev.data);
          if ((msg.type === 'tag_updated' || msg.type === 'sheet_synced') && state.isDash) loadDash(true);
        } catch (e) {}
      };
    } catch (e) {}
  }
}
