import { API_URL, $, LS, state, isBoss, cacheKey, getQ, setQ, say, beep } from './store.js';

const READ = ['getTag', 'getTagList', 'getProjectList', 'lookupItem', 'codeLocations'];

export function setOffline(v) {
  const el = $('off');
  if (el) el.style.display = v ? '' : 'none';
}

export function applyRole(onApplyTagMode) {
  $('who').textContent = state.session ? '👤 ' + state.session.name + (isBoss() ? ' (giám sát)' : '') : 'Chưa đăng nhập (chỉ xem)';
  $('btnLogin').style.display = state.session ? 'none' : '';
  $('btnLogout').style.display = state.session ? '' : 'none';
  if ($('bossHero')) $('bossHero').style.display = isBoss() ? '' : 'none';
  if ($('user')) $('user').value = state.session ? state.session.name : '';
  if (state.cur && onApplyTagMode) onApplyTagMode();
}

export function askLogin() {
  return new Promise(res => {
    const box = $('loginBox');
    box.style.display = 'flex';
    $('loginPin').value = '';
    $('loginErr').textContent = '';
    setTimeout(() => $('loginPin').focus(), 50);
    const done = v => { box.style.display = 'none'; res(v); };
    $('loginCancel').onclick = () => done(false);
    $('loginPin').onkeydown = e => { if (e.key === 'Enter') $('loginOk').click(); };
    $('loginOk').onclick = async () => {
      try {
        state.session = await run('login', $('loginPin').value.trim());
        LS.set('session', state.session);
        applyRole();
        done(true);
      } catch (e) {
        $('loginErr').textContent = e.message;
      }
    };
  });
}

export const ensureLogin = async () => (state.session ? true : askLogin());

export async function run(fn, ...args) {
  const body = { fn, args, token: state.session ? state.session.token : '', device: state.device };
  if (state.sheetId) body.sheetId = state.sheetId;
  const ck = cacheKey(fn, args);
  let data;
  try {
    const res = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'text/plain;charset=utf-8' },
      body: JSON.stringify(body)
    });
    if (!res.ok) throw new TypeError('HTTP ' + res.status);
    data = await res.json();
  } catch (e) {
    if (e instanceof TypeError) {
      if (READ.includes(fn)) {
        const c = LS.get(ck, null);
        if (c !== null) { setOffline(true); return c; }
      }
      setOffline(true);
      const er = new Error('Không có mạng.');
      er.offline = true;
      throw er;
    }
    throw e;
  }
  setOffline(false);
  if (data.needLogin) {
    state.session = null;
    LS.set('session', null);
    applyRole();
    const er = new Error(data.error);
    er.needLogin = true;
    throw er;
  }
  if (data.error) throw new Error(data.error);
  if (READ.includes(fn)) LS.set(ck, data.result);
  return data.result;
}

let syncing = false;

export async function syncOne(idx, onRefreshModal) {
  const q = getQ();
  const item = q[idx];
  if (!item) return;
  if (!state.session && !(await askLogin())) return say('Cần đăng nhập PIN để đồng bộ.', 'err');
  try {
    const r = await run('saveTag', item.p);
    if (r.conflict) {
      item.err = 'Xung đột: thẻ vừa bị sửa trên server. Bấm "Ghi đè" hoặc "Xóa".';
      item.p.version = null;
      setQ(q);
      beep(false);
    } else if (!r.ok) {
      item.err = r.error || 'Lỗi không rõ';
      setQ(q);
      beep(false);
    } else {
      q.splice(idx, 1);
      setQ(q);
      beep(true);
      say('Đã đồng bộ thẻ ' + item.p.tagId + '.', 'ok');
    }
  } catch (e) {
    if (e.needLogin) return syncOne(idx, onRefreshModal);
    item.err = e.message || String(e);
    setQ(q);
    say(item.err, 'err');
  }
  if (onRefreshModal) onRefreshModal();
}

export async function sync(manual, onRefreshModal) {
  if (syncing || !getQ().length) return;
  syncing = true;
  try {
    let q = getQ(), ok = 0;
    while (q.length) {
      if (!state.session) {
        if (manual && await askLogin()) continue;
        say('Cần đăng nhập PIN để đồng bộ.', 'err');
        break;
      }
      try {
        const r = await run('saveTag', q[0].p);
        if (!r.ok) {
          q[0].err = r.conflict ? 'Xung đột dữ liệu với server' : (r.error || 'Lỗi');
          if (r.conflict) q[0].p.version = null;
          setQ(q);
          say('Thẻ ' + q[0].p.tagId + ': ' + q[0].err, 'err');
          break;
        }
        ok++;
        q.shift();
        setQ(q);
      } catch (e) {
        if (e.offline) break;
        if (e.needLogin) continue;
        say(e.message, 'err');
        break;
      }
    }
    if (ok) { beep(true); say('Đã đồng bộ ' + ok + ' thẻ.', 'ok'); }
    if (onRefreshModal && $('syncModal').style.display === 'flex') onRefreshModal();
  } finally {
    syncing = false;
  }
}
