import { API_URL, FE_VERSION, CONFIG, ROLE_LABELS, $, LS, state, isBoss, can, cacheKey, clearUserCache, partitionOfflineQueue, getQ, setQ, say, beep } from './store.js';
import { compareMajorMinor } from './core.js';

const READ = ['getTag', 'getTagList', 'getProjectList', 'lookupItem', 'codeLocations', 'getLocations'];

export function setOffline(v) {
  const el = $('off');
  if (el) el.style.display = v ? '' : 'none';
}

export function applyRole(onApplyTagMode) {
  const roleLbl = state.session ? (ROLE_LABELS[state.session.role] || state.session.role) : '';
  $('who').textContent = state.session ? `👤 ${state.session.name} (${roleLbl})` : 'Chưa đăng nhập (chỉ xem)';
  $('btnLogin').style.display = state.session ? 'none' : '';
  $('btnLogout').style.display = state.session ? '' : 'none';
  if ($('bossHero')) $('bossHero').style.display = can('view_dashboard') ? '' : 'none';
  if ($('user')) $('user').value = state.session ? state.session.name : '';
  const ft = $('appFooter');
  if (ft) {
    const ver = state.serverVersion || (state.session && state.session.version) || '';
    const perCode = state.periodCode || (state.session && state.session.period) || '';
    const perSt = state.periodStatus || (state.session && state.session.periodStatus) || '';
    const perTxt = perCode ? ` · Kỳ ${perCode} (${perSt || 'Mở'})` : '';
    ft.textContent = `${CONFIG.APP_NAME || 'Hệ thống Thẻ Kiểm Đếm QR'}${ver ? ' · ' + ver : ''}${perTxt}`;
  }
  if (state.cur && onApplyTagMode) onApplyTagMode();
}

export function checkVersionSync(beVersion) {
  if (!beVersion) return;
  state.serverVersion = String(beVersion);
  applyRole();
  const cmp = compareMajorMinor(state.serverVersion, FE_VERSION);
  if (cmp === 'patch') {
    console.info(`[version] Khác patch: BE=${state.serverVersion}, FE=${FE_VERSION} (không cần tải lại).`);
    return;
  }
  if (cmp === 'major_minor') {
    const reloadKey = 'reloaded_for_ver';
    const already = sessionStorage.getItem(reloadKey);
    if (already !== state.serverVersion) {
      sessionStorage.setItem(reloadKey, state.serverVersion);
      say(`Phiên bản máy chủ (${state.serverVersion}) khác ứng dụng (${FE_VERSION}). Đang xóa cache và tải lại...`, 'info');
      (async () => {
        try {
          if ('caches' in window) {
            const keys = await caches.keys();
            await Promise.all(keys.map(k => caches.delete(k)));
          }
        } catch (e) {}
        location.reload();
      })();
    } else {
      say(`Phiên bản máy chủ (${state.serverVersion}) khác ứng dụng (${FE_VERSION}). Vui lòng tải lại trang để cập nhật.`, 'err');
    }
  }
}

export async function pingServer() {
  if (!state.sheetId) return null;
  try {
    const r = await run('ping');
    if (r) {
      if (r.period) state.periodCode = r.period;
      if (r.periodStatus) state.periodStatus = r.periodStatus;
      if (r.version) checkVersionSync(r.version);
      else applyRole();
    }
    return r;
  } catch (e) { return null; }
}

export function askChangePin(oldPinPrefill = '') {
  return new Promise(res => {
    const box = $('changePinBox');
    if (!box) return res(false);
    box.style.display = 'flex';
    $('cpOld').value = oldPinPrefill || '';
    $('cpNew').value = '';
    $('cpNew2').value = '';
    $('cpErr').textContent = '';
    setTimeout(() => (oldPinPrefill ? $('cpNew') : $('cpOld')).focus(), 50);
    $('cpOk').onclick = async () => {
      const o = $('cpOld').value.trim(), n1 = $('cpNew').value.trim(), n2 = $('cpNew2').value.trim();
      if (!/^\d{6,}$/.test(n1)) { $('cpErr').textContent = 'Mã PIN mới phải gồm ít nhất 6 chữ số.'; return; }
      if (n1 !== n2) { $('cpErr').textContent = 'Nhập lại mã PIN mới chưa khớp.'; return; }
      try {
        const r = await run('changePin', o, n1);
        if (state.session) {
          if (r && r.token) state.session.token = r.token;
          if (r && Array.isArray(r.permissions)) state.session.permissions = r.permissions;
          state.session.mustChangePin = false;
          LS.set('session', state.session);
        }
        box.style.display = 'none';
        say('Đổi mã PIN thành công.', 'ok');
        res(true);
      } catch (e) {
        $('cpErr').textContent = e.message || String(e);
      }
    };
  });
}

export function askLogin() {
  return new Promise(res => {
    const box = $('loginBox');
    box.style.display = 'flex';
    const lastU = LS.get('lastUser', '');
    if ($('loginName')) $('loginName').value = lastU;
    $('loginPin').value = '';
    $('loginErr').textContent = '';
    setTimeout(() => (lastU ? $('loginPin') : ($('loginName') || $('loginPin'))).focus(), 50);
    const done = v => { box.style.display = 'none'; res(v); };
    $('loginCancel').onclick = () => done(false);
    $('loginPin').onkeydown = e => { if (e.key === 'Enter') $('loginOk').click(); };
    if ($('loginName')) $('loginName').onkeydown = e => { if (e.key === 'Enter') $('loginPin').focus(); };
    $('loginOk').onclick = async () => {
      const nameVal = $('loginName') ? $('loginName').value.trim() : '';
      const pinVal = $('loginPin').value.trim();
      if (!nameVal || !pinVal) { $('loginErr').textContent = 'Vui lòng nhập đầy đủ Tên tài khoản và mã PIN.'; return; }
      try {
        const prevName = state.session ? state.session.name : '';
        const prevRole = state.session ? state.session.role : '';
        const nextSess = await run('login', nameVal, pinVal);
        if (prevName && (prevName !== nextSess.name || prevRole !== nextSess.role)) {
          const qLen = getQ().length;
          if (qLen > 0 && !confirm(`Đang còn ${qLen} thẻ chờ đồng bộ trong hàng đợi offline của phiên trước. Bạn vẫn muốn chuyển sang tài khoản "${nextSess.name}"? (Hàng đợi sẽ được giữ nguyên).`)) {
            return;
          }
          clearUserCache();
        }
        state.session = nextSess;
        if (nextSess.period) state.periodCode = nextSess.period;
        if (nextSess.periodStatus) state.periodStatus = nextSess.periodStatus;
        if (nextSess.version) checkVersionSync(nextSess.version);
        LS.set('lastUser', nameVal);
        LS.set('session', state.session);
        applyRole();
        box.style.display = 'none';
        if (state.session.mustChangePin) {
          const ok = await askChangePin(pinVal);
          return res(ok);
        }
        res(true);
      } catch (e) {
        $('loginErr').textContent = e.message;
      }
    };
  });
}

export const ensureLogin = async () => (state.session ? true : askLogin());

export async function run(fn, ...args) {
  const MAX_BUSY_RETRIES = 2;
  for (let attempt = 0; attempt <= MAX_BUSY_RETRIES; attempt++) {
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
    // Tự thử lại có giới hạn (tối đa 2 lần) khi BE báo "Hệ thống đang bận"
    if (data.error && String(data.error).includes('Hệ thống đang bận') && attempt < MAX_BUSY_RETRIES) {
      await new Promise(r => setTimeout(r, 700 * (attempt + 1) + Math.floor(Math.random() * 250)));
      continue;
    }
    if (data.mustChangePin) {
      await askChangePin();
      return run(fn, ...args);
    }
    if (data.needLogin) {
      clearUserCache();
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
}

let syncing = false;

export async function syncOne(idx, onRefreshModal) {
  const q = getQ();
  const item = q[idx];
  if (!item) return;
  if (!state.session && !(await askLogin())) return say('Cần đăng nhập PIN để đồng bộ.', 'err');
  if (item.userName && item.userName.toLowerCase() !== state.session.name.toLowerCase()) {
    return say(`Thẻ này thuộc phiên của ${item.userName}, không thể gửi bằng tài khoản hiện tại.`, 'err');
  }
  if (item.sheetId && item.sheetId !== state.sheetId) {
    return say('Thẻ này thuộc file Google Sheet khác.', 'err');
  }
  try {
    const r = await run('saveTag', item.p);
    if (r.conflict) {
      item.conflict = true;
      item.err = can('approve_diff')
        ? 'Xung đột: thẻ vừa được cập nhật trên hệ thống. Chọn "Ghi đè" hoặc "Xóa".'
        : 'Xung đột: thẻ vừa được cập nhật. Vui lòng báo Giám sát xử lý hoặc chọn "Xóa".';
      if (can('approve_diff')) item.p.forceOverwrite = true;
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
        say('Cần đăng nhập để đồng bộ.', 'err');
        break;
      }
      const part = partitionOfflineQueue(q, state.session.name, state.sheetId);
      if (!part.mine.length) {
        if (manual && part.others.length) {
          say(`Còn ${part.others.length} thẻ chờ của ${part.otherOwners.join(', ')}. Không gửi bằng tài khoản hiện tại.`, 'info');
        }
        break;
      }
      const targetIdx = part.mine[0].idx;
      const item = q[targetIdx];
      try {
        const r = await run('saveTag', item.p);
        if (!r.ok) {
          item.conflict = !!r.conflict;
          item.err = r.conflict
            ? (can('approve_diff') ? 'Xung đột dữ liệu — bấm Ghi đè hoặc Xóa' : 'Xung đột dữ liệu — cần Giám sát xử lý')
            : (r.error || 'Lỗi');
          if (r.conflict && can('approve_diff')) item.p.forceOverwrite = true;
          setQ(q);
          say('Thẻ ' + item.p.tagId + ': ' + item.err, 'err');
          break;
        }
        ok++;
        q.splice(targetIdx, 1);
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
