import { $, esc, state, isBoss, can, ROLE_LABELS, projLink, getCached, skelCards, say } from '../store.js';
import { run, askLogin } from '../api.js';

export function renderProjects(list) {
  if (!list || !list.length) {
    $('projList').innerHTML = '<div class="card hint">Chưa có dự án nào.</div>';
    return;
  }
  const sum = k => list.reduce((s, p) => s + p[k], 0);
  const card = (href, name, code, p, isAll) => {
    const pct = p.assigned ? Math.round(p.counted * 100 / p.assigned) : 0;
    return `<a class="card proj-card${isAll ? ' proj-all' : ''}" href="${href}">
      <div class="proj-head"><div><span class="pn">${esc(name)}</span>${code ? `<span class="pc">${esc(code)}</span>` : ''}</div><span class="proj-pct">${pct}%</span></div>
      <div class="proj-stats"><div><b>${p.total}</b>thẻ</div><div><b>${p.assigned}</b>đã gán hàng</div><div><b>${p.counted}</b>đã đếm</div></div>
      <div class="bar"><i style="width:${pct}%"></i></div></a>`;
  };
  $('projList').innerHTML =
    (list.length > 1 ? card(projLink('ALL'), 'Tất cả dự án', 'Tổng hợp', { total: sum('total'), assigned: sum('assigned'), counted: sum('counted') }, true) : '') +
    list.map(p => card(projLink(p.code), p.label, p.code, p, false)).join('');
}

export async function initHome() {
  const boss = can('view_dashboard');
  $('title').textContent = boss ? 'Quản trị kiểm kê' : 'Chọn dự án';
  $('chip').style.display = boss ? '' : 'none';
  if (boss) { $('chip').textContent = ROLE_LABELS[state.session.role] || 'Giám sát'; $('chip').className = 'chip proj'; }
  if ($('bossHero')) $('bossHero').style.display = boss ? '' : 'none';
  $('homeView').style.display = '';
  const cached = getCached('getProjectList');
  if (cached) renderProjects(cached);
  else $('projList').innerHTML = skelCards(3);
  try {
    renderProjects(await run('getProjectList'));
  } catch (e) {
    if (e.needLogin) {
      $('projList').innerHTML = '<div class="card hint">Vui lòng bấm <b>🔑 Đăng nhập</b> và nhập mã PIN để xem danh sách dự án.</div>';
      if (await askLogin()) return state.route();
      return;
    }
    if (!cached) { $('projList').innerHTML = ''; say(e.message || e, 'err'); }
  }
}
