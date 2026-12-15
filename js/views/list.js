import { $, LS, esc, state, isBoss, normLoc, assigned, counted, tagLink, homeLink, getCached, say } from '../store.js';
import { cardStatusLabel } from '../core.js';
import { run, askLogin } from '../api.js';
import { enhanceSelect, syncSelect } from '../ui.js';

export const FILTERS = [
  ['assigned', 'Đã gán'], ['todo', 'Chưa đếm'], ['done', 'Đã đếm'],
  ['diff', 'Lệch', 1], ['re', 'Đếm lần 2'], ['warn', 'Cảnh báo', 1],
  ['empty', 'Thẻ trống'], ['all', 'Tất cả']
];

export const PRED = {
  assigned,
  todo: t => assigned(t) && !counted(t),
  done: counted,
  diff: t => counted(t) && t.variance !== '' && t.variance != null && Number(t.variance) !== 0,
  re: t => !!t.needs2,
  warn: t => !!t.flag,
  empty: t => !assigned(t),
  all: () => true
};

export const listState = {
  flt: LS.get('flt', 'assigned'),
  sortBy: LS.get('sort', 'loc'),
  limit: 100,
  collapsed: new Set()
};

const groupOf = t => {
  const parts = normLoc(t.location).split('-').filter(Boolean);
  if (!parts.length) return { k: '(chưa có vị trí)', lbl: 'Chưa có vị trí' };
  if (parts.length >= 2 && /^[A-Z]+$/.test(parts[1])) {
    return { k: `${parts[0]}-${parts[1]}`, lbl: `Dãy ${parts[0]} · Tầng ${parts[1]}` };
  }
  return { k: parts[0], lbl: `Dãy ${parts[0]}` };
};

function badge(t) {
  const lbl = cardStatusLabel(t, isBoss());
  if (!lbl) return '';
  if (t.needs2) return `<span class="vb re">${esc(lbl)}</span>`;
  if (Number(t.grp_tags || 1) >= 2) return `<span class="vb ok">${esc(lbl)}</span>`;
  if (isBoss() && t.variance !== '' && t.variance != null) {
    const v = Number(t.variance);
    return v === 0 ? '<span class="vb ok">Khớp</span>' : `<span class="vb ${v > 0 ? 'pos' : 'neg'}">${v > 0 ? '+' : ''}${v}</span>`;
  }
  return `<span class="vb ok">${esc(lbl)}</span>`;
}

export function renderList(keepLimit) {
  if (!keepLimit) listState.limit = 100;
  if (!PRED[listState.flt] || (['diff', 'warn'].includes(listState.flt) && !isBoss())) listState.flt = 'assigned';
  $('chips').innerHTML = FILTERS.filter(f => !f[2] || isBoss())
    .map(f => `<button class="fc ${f[0] === listState.flt ? 'on' : ''}" data-f="${f[0]}">${f[1]}</button>`).join('');
  $('sortBy').value = listState.sortBy;
  syncSelect('sortBy');

  const q = $('q').value.trim().toLowerCase();
  let rows = state.allTags.filter(PRED[listState.flt]).filter(t => !q || Object.values(t).join(' ').toLowerCase().includes(q));
  const byLoc = (a, b) => {
    const la = normLoc(a.location), lb = normLoc(b.location);
    if (!la !== !lb) return la ? 1 : -1;
    return la.localeCompare(lb, undefined, { numeric: true }) || a.tag_id.localeCompare(b.tag_id, undefined, { numeric: true });
  };
  rows.sort(listState.sortBy === 'loc' ? byLoc : (a, b) => a.tag_id.localeCompare(b.tag_id, undefined, { numeric: true }));
  sessionStorage.setItem('order', JSON.stringify(rows.map(t => [t.tag_id, counted(t) ? 1 : 0, assigned(t) ? 1 : 0])));

  const rs = {};
  state.allTags.filter(assigned).forEach(t => {
    const gk = groupOf(t).k;
    const r = rs[gk] || (rs[gk] = [0, 0]);
    r[0]++;
    if (counted(t)) r[1]++;
  });

  const showProj = state.projId === 'ALL';
  const visible = rows.slice(0, listState.limit);
  let html = '';
  let lastR = null;
  const grpKeys = [];
  if (!visible.length) html = '<div class="hint" style="padding:12px 4px">Không có thẻ nào phù hợp.</div>';
  visible.forEach(t => {
    const g = listState.sortBy === 'loc' ? groupOf(t) : null;
    if (g && g.k !== lastR) {
      lastR = g.k;
      grpKeys.push(g.k);
      const s = rs[g.k] || [0, 0];
      const pct = s[0] ? Math.round(s[1] * 100 / s[0]) : 0;
      const isShut = listState.collapsed.has(g.k);
      const isDone = s[0] > 0 && s[1] >= s[0];
      html += `<div class="tgrp${isDone ? ' done' : ''}${isShut ? ' shut' : ''}" data-grp="${esc(g.k)}">
        <span class="tgrp-l"><span class="tgrp-arr">▾</span><span>${esc(g.lbl)}</span></span>
        <span class="tgrp-r">${isDone ? '✓ ' : ''}${s[1]}/${s[0]} (${pct}%)</span>
      </div>`;
    }
    if (g && listState.collapsed.has(g.k)) return;
    const warn = t.flag ? ' <span title="' + esc(t.flag) + '">⚠</span>' : '';
    const hs = isBoss() ? `<span class="trow-ht">HT: ${esc(t.qty_system !== '' && t.qty_system != null ? t.qty_system : '-')}</span>` : '';
    const ct = t.hidden1 ? '✓' : (t.qty_counted !== '' && t.qty_counted != null ? t.qty_counted : '-');
    const locPill = t.location ? `<span class="trow-loc">${esc(t.location)}</span>` : '';
    const projTag = showProj ? `<span class="hint" style="margin:0">· ${esc(t.projectLabel)}</span>` : '';
    const outTag = t.out_of_invent ? ' <span class="vb re" title="Hàng ngoài invent">Ngoài invent</span>' : '';
    const desc = [t.item_code, t.item_name].filter(Boolean).join(' · ') || '(Chưa gán sản phẩm)';
    html += `<div class="trow" data-id="${esc(t.tag_id)}">
      <div class="trow-1">
        <div class="trow-id"><span class="dot ${assigned(t) ? 'ok' : 'empty'}"></span><a href="${tagLink(t.tag_id, t.project)}">${esc(t.tag_id)}</a>${locPill}${warn}${outTag}${projTag}</div>
        <div class="trow-qty"><span>${esc(ct)}</span>${badge(t)}</div>
      </div>
      <div class="trow-2"><span class="trow-desc">${esc(desc)}</span>${hs}</div>
    </div>`;
  });
  $('listTable').innerHTML = html;

  const rem = rows.length - visible.length;
  $('btnMoreList').style.display = rem > 0 ? '' : 'none';
  if (rem > 0) $('btnMoreList').textContent = `Xem thêm 100 thẻ (còn ${rem} thẻ)`;
  const n = state.allTags.length, a = state.allTags.filter(assigned).length, c = state.allTags.filter(counted).length;
  const allShut = grpKeys.length > 0 && grpKeys.every(k => listState.collapsed.has(k));
  const togHtml = (listState.sortBy === 'loc' && grpKeys.length > 1)
    ? `<button type="button" class="link-btn" id="btnToggleAllGrp">${allShut ? 'Mở tất cả tầng ▾' : 'Thu gọn tất cả ▴'}</button>` : '';
  $('listStat').innerHTML = `<div class="list-stat-row"><span>${n} thẻ · ${a} đã gán · ${c} đã đếm (${visible.length}/${rows.length})</span>${togHtml}</div>`;
  const btnTog = $('btnToggleAllGrp');
  if (btnTog) {
    btnTog.onclick = () => {
      if (allShut) listState.collapsed.clear();
      else grpKeys.forEach(k => listState.collapsed.add(k));
      renderList(true);
    };
  }
}

export async function initList() {
  $('chip').style.display = 'none';
  $('listView').style.display = '';
  $('listBack').href = homeLink();
  $('title').textContent = state.projId === 'ALL' ? 'Tất cả dự án' : 'Dự án ' + state.projId;
  $('sortBy').value = listState.sortBy;
  enhanceSelect('sortBy');
  $('quickL').checked = LS.get('quick', false);
  if (state.presetFlt) {
    listState.flt = state.presetFlt;
    state.presetFlt = '';
  }
  if (state.presetQ !== undefined && state.presetQ !== '') {
    $('q').value = state.presetQ;
    state.presetQ = '';
  }

  const cTags = getCached('getTagList', state.projId);
  const cProjs = getCached('getProjectList');
  if (cTags) {
    state.allTags = cTags;
    if (state.projId !== 'ALL' && cProjs) {
      const p = cProjs.find(x => x.code === state.projId);
      if (p) { $('title').textContent = p.label; $('chip').style.display = ''; $('chip').textContent = p.code; $('chip').className = 'chip proj'; }
    }
    renderList();
  } else {
    $('listTable').innerHTML = Array.from({ length: 6 }, () => '<div class="skel" style="height:52px;margin:6px 0"></div>').join('');
  }

  try {
    const [tags, projs] = await Promise.all([run('getTagList', state.projId), run('getProjectList')]);
    state.allTags = tags;
    if (state.projId !== 'ALL') {
      const p = projs.find(x => x.code === state.projId);
      $('title').textContent = p ? p.label : 'Dự án ' + state.projId;
      if (p) { $('chip').style.display = ''; $('chip').textContent = p.code; $('chip').className = 'chip proj'; }
    }
    renderList(true);
  } catch (e) {
    if (e.needLogin) {
      $('listTable').innerHTML = '<div class="hint" style="padding:12px 4px">Vui lòng đăng nhập mã PIN để xem danh sách thẻ.</div>';
      if (await askLogin()) return state.route();
      return;
    }
    if (!cTags) { say(e.message || e, 'err'); $('listTable').innerHTML = ''; }
  }
}
