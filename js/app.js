import { $, LS, CONFIG, FIELDS, state, baseUrl, pq, tagLink, projLink, localToday, normLoc, clearUserCache, getQ, setQ, say, beep, parseQrParams } from './store.js';
import { run, askLogin, applyRole, ensureLogin, sync, syncOne, pingServer } from './api.js';
import { syncSelect, stopScan, openScanTag, openSyncModal } from './ui.js';
import { initHome } from './views/home.js';
import { initList, renderList, listState } from './views/list.js';
import { initTag, applyMode, save, doSave, saveC2, doApproveDiff, doReprintTag, lookup, formFields, stepTag, onQtyInput, onBoxInput, showPhoto, parsePhotoRefs, loadProductPhoto, setCachedProdPhoto, resizeImg } from './views/tag.js';
import { initDash, loadDash, dashState } from './views/dash.js';

export function navigate(url) {
  if (url === location.href) return;
  history.pushState(null, '', url);
  route();
  window.scrollTo(0, 0);
}

export function route() {
  const parsed = parseQrParams(location.search);
  if (parsed.sheetId) { state.sheetId = parsed.sheetId; LS.set('sheetId', parsed.sheetId); }
  state.tagId = parsed.tagId;
  state.projId = parsed.projId;
  state.isDash = parsed.isDash;

  ['homeView', 'listView', 'tagView', 'dashView'].forEach(id => { $(id).style.display = 'none'; });
  $('stickyBar').style.display = 'none';
  document.querySelector('.wrap').classList.remove('wide');
  if (dashState.timer) { clearInterval(dashState.timer); dashState.timer = null; }
  $('dashLink').href = baseUrl() + '?' + (state.sheetId ? pq() + '&' : '') + 'd=1';

  if (!state.sheetId) {
    $('homeView').style.display = '';
    $('projList').innerHTML = '<div class="card hint">Thiếu mã file dữ liệu (tham số <b>?p=...</b>). Vui lòng quét mã QR trên thẻ hoặc mở đường dẫn do Quản trị cung cấp.</div>';
    return;
  }

  if (state.isDash) return initDash();
  if (state.tagId) return initTag();
  if (state.projId) return initList();
  return initHome();
}

state.navigate = navigate;
state.route = route;

function bindEventsOnce() {
  document.addEventListener('click', ev => {
    document.querySelectorAll('.csel.open').forEach(x => x.classList.remove('open'));
    const a = ev.target.closest('a[href]');
    if (!a || a.target === '_blank' || a.hasAttribute('download') || ev.metaKey || ev.ctrlKey || ev.shiftKey) return;
    try {
      const u = new URL(a.href, location.href);
      if (u.origin === location.origin && u.pathname === location.pathname) { ev.preventDefault(); navigate(u.href); }
    } catch (e) {}
  });

  $('btnScan').onclick = openScanTag;
  $('scanClose').onclick = stopScan;
  $('btnLogin').onclick = async () => {
    if (await askLogin()) { applyRole(applyMode); beep(true); say('Đăng nhập thành công.', 'ok'); route(); }
  };
  $('btnLogout').onclick = () => {
    const qLen = getQ().length;
    if (qLen > 0 && !confirm(`Còn ${qLen} thẻ chờ đồng bộ trong hàng đợi offline. Hàng đợi sẽ không bị xóa, nhưng bạn cần đăng nhập lại để đồng bộ. Tiếp tục đăng xuất?`)) {
      return;
    }
    clearUserCache();
    state.session = null;
    state.cur = null;
    state.allTags = [];
    LS.set('session', null);
    applyRole(applyMode);
    say('Đã đăng xuất và xóa bộ nhớ đệm phiên.', 'ok');
    route();
  };
  $('btnBossRe').onclick = () => { state.presetFlt = 're'; navigate(projLink('ALL')); };
  $('btnBossDiff').onclick = () => { state.presetFlt = 'diff'; navigate(projLink('ALL')); };

  $('listTable').addEventListener('click', ev => {
    const grp = ev.target.closest('[data-grp]');
    if (grp) {
      const k = grp.dataset.grp;
      if (listState.collapsed.has(k)) listState.collapsed.delete(k);
      else listState.collapsed.add(k);
      renderList(true);
      return;
    }
    if (ev.target.closest('a')) return;
    const row = ev.target.closest('[data-id]');
    if (row) navigate(tagLink(row.dataset.id));
  });
  $('chips').addEventListener('click', ev => {
    const b = ev.target.closest('[data-f]');
    if (b) { listState.flt = b.dataset.f; LS.set('flt', listState.flt); renderList(); }
  });
  $('sortBy').onchange = () => {
    listState.sortBy = $('sortBy').value; LS.set('sort', listState.sortBy); syncSelect('sortBy'); renderList();
  };
  $('quickL').onchange = () => LS.set('quick', $('quickL').checked);
  $('q').addEventListener('input', () => renderList());
  $('btnMoreList').onclick = () => { listState.limit += 100; renderList(true); };

  $('quick').onchange = () => LS.set('quick', $('quick').checked);
  $('btnCalcToggle').onclick = () => {
    const box = $('calcBox'), open = box.style.display === 'none';
    box.style.display = open ? '' : 'none';
    $('btnCalcToggle').textContent = open ? '🧮 Ẩn tính thùng / lẻ ▴' : '🧮 Tính theo thùng / lẻ ▾';
  };
  $('btnStickySave').onclick = () => save(false);
  $('btnStickyNext').onclick = () => save(true);
  $('btnPrevTag').onclick = () => stepTag(-1);
  $('btnNextTag').onclick = () => stepTag(1);
  $('btnLookup').onclick = lookup;
  $('btnScanItem').onclick = () => import('./ui.js').then(m => m.scan('Quét mã vạch sản phẩm', t => { beep(true); $('item_code').value = String(t).trim(); lookup(); }));
  $('item_code').addEventListener('change', lookup);
  $('location').addEventListener('change', () => {
    $('location').value = $('location').value.trim().toUpperCase();
    const val = $('location').value, nVal = normLoc(val);
    const msgs = [];
    if (state.cur && state.cur.location && nVal !== normLoc(state.cur.location)) {
      msgs.push(`Thẻ này đang ghi ở ${state.cur.location}. Lưu sẽ hỏi xác nhận chuyển vị trí.`);
    }
    if (val && state.locSuggestions && state.locSuggestions.length && !state.locSuggestions.some(l => normLoc(l) === nVal)) {
      msgs.push(`Cảnh báo: vị trí "${val}" chưa có trong dữ liệu tồn kho.`);
    }
    $('locInfo').textContent = msgs.join(' ');
    if ($('item_code').value.trim()) lookup();
  });
  $('qty_counted').addEventListener('input', onQtyInput);
  $('boxes').addEventListener('input', onBoxInput);
  $('loose').addEventListener('input', onBoxInput);
  $('btnToday').onclick = () => { $('last_count_date').value = localToday(); };
  $('btnRecount').onclick = () => {
    const reason = prompt('Đếm lại: mở khóa thẻ, xóa số thực tế và số lần 2.\nBắt buộc nhập lý do:');
    if (reason === null) return;
    if (!reason.trim()) return say('Vui lòng nhập lý do khi Đếm lại.', 'err');
    const f = formFields(); f.qty_counted = ''; doSave(f, 'ĐẾM LẠI', false, reason.trim());
  };
  $('btnClear').onclick = () => {
    const reason = prompt('Gỡ thẻ: Xóa toàn bộ dữ liệu sản phẩm hiện tại để dùng cho mã khác.\nBắt buộc nhập lý do:');
    if (reason === null) return;
    if (!reason.trim()) return say('Vui lòng nhập lý do khi Gỡ thẻ.', 'err');
    doSave(Object.fromEntries(FIELDS.map(f => [f, ''])), 'GỠ THẺ', false, reason.trim());
  };
  $('c2Save').onclick = () => saveC2(false);
  $('c2Accept').onclick = () => saveC2(true);
  if ($('btnApproveSave')) $('btnApproveSave').onclick = doApproveDiff;
  if ($('btnReprint')) $('btnReprint').onclick = doReprintTag;
  let photoUploadBusy = false, lastPhotoUploadAt = 0;
  const checkPhotoCooldown = () => {
    if (photoUploadBusy) { say('Đang tải ảnh trước đó, vui lòng chờ xong...', 'info'); return false; }
    const waitMs = 3000 - (Date.now() - lastPhotoUploadAt);
    if (waitMs > 0) { say(`Vui lòng chờ ${Math.ceil(waitMs / 1000)} giây trước khi tải ảnh tiếp theo.`, 'err'); return false; }
    return true;
  };
  const handleIncidentPhoto = async e => {
    const f = e.target.files[0]; e.target.value = ''; if (!f) return;
    if (!checkPhotoCooldown()) return;
    if (!(await ensureLogin())) return;
    if (parsePhotoRefs(state.cur && state.cur.photo_url).length >= 3) {
      return say('Mỗi thẻ chỉ lưu tối đa 3 ảnh sự cố. Hãy xóa bớt ảnh cũ trước khi thêm.', 'err');
    }
    photoUploadBusy = true;
    try {
      say('Đang nén và tải ảnh sự cố...', 'info');
      const b64 = await resizeImg(f);
      if (!b64 || b64.length > 2650000) {
        return say('Ảnh sau nén vẫn vượt quá 2MB. Hãy chụp lại với độ phân giải thấp hơn.', 'err');
      }
      const r = await run('uploadPhoto', { tagId: state.tagId, data: b64 });
      lastPhotoUploadAt = Date.now();
      state.cur.photo_url = r.url; showPhoto(); beep(true); say('Đã tải ảnh sự cố lên.', 'ok');
    } catch (er) {
      say(er.offline ? 'Cần có mạng để tải ảnh.' : (er.message || er), 'err');
    } finally { photoUploadBusy = false; }
  };
  if ($('photoIn')) $('photoIn').onchange = handleIncidentPhoto;
  if ($('photoPickIn')) $('photoPickIn').onchange = handleIncidentPhoto;

  const handleProductPhoto = async e => {
    const f = e.target.files[0]; e.target.value = ''; if (!f) return;
    if (!checkPhotoCooldown()) return;
    if (!(await ensureLogin())) return;
    const code = $('item_code') ? $('item_code').value.trim().toUpperCase() : '';
    if (!code) return say('Vui lòng nhập Mã sản phẩm trước khi tải ảnh mẫu.', 'err');
    photoUploadBusy = true;
    try {
      say('Đang nén và cập nhật ảnh mẫu sản phẩm...', 'info');
      const b64 = await resizeImg(f, 800, 0.72);
      if (!b64 || b64.length > 2650000) {
        return say('Ảnh sau nén vẫn vượt quá 2MB. Hãy chọn ảnh nhẹ hơn.', 'err');
      }
      const r = await run('uploadProductPhoto', { itemCode: code, data: b64 });
      lastPhotoUploadAt = Date.now();
      if (r && (r.dataUri || r.photoUrl)) setCachedProdPhoto(code, r.dataUri, r.photoUrl);
      loadProductPhoto(code);
      beep(true); say(`Đã cập nhật ảnh mẫu cho mã ${code}.`, 'ok');
    } catch (er) {
      say(er.offline ? 'Cần có mạng để tải ảnh sản phẩm.' : (er.message || er), 'err');
    } finally { photoUploadBusy = false; }
  };
  if ($('prodPhotoCam')) $('prodPhotoCam').onchange = handleProductPhoto;
  if ($('prodPhotoPick')) $('prodPhotoPick').onchange = handleProductPhoto;

  $('pmClose').onclick = () => { $('photoModal').style.display = 'none'; $('pmImg').src = ''; };
  $('photoModal').onclick = ev => { if (ev.target === $('photoModal')) { $('photoModal').style.display = 'none'; $('pmImg').src = ''; } };

  $('dmClose').onclick = () => { $('dashModal').style.display = 'none'; };
  $('dashModal').onclick = ev => { if (ev.target === $('dashModal')) $('dashModal').style.display = 'none'; };
  $('dashProj').onchange = () => { dashState.proj = $('dashProj').value; loadDash(false, false); };
  $('btnDashRefresh').onclick = () => loadDash(false, true);

  $('sync').onclick = openSyncModal;
  $('syncClose').onclick = () => { $('syncModal').style.display = 'none'; };
  $('syncModal').onclick = ev => { if (ev.target === $('syncModal')) $('syncModal').style.display = 'none'; };
  $('syncNowBtn').onclick = () => sync(true, openSyncModal);
  $('syncBody').onclick = ev => {
    const del = ev.target.closest('[data-delq]');
    if (del) { const q = getQ(); q.splice(Number(del.dataset.delq), 1); setQ(q); openSyncModal(); return; }
    const ret = ev.target.closest('[data-retryq]');
    if (ret) syncOne(Number(ret.dataset.retryq), openSyncModal);
  };

  window.addEventListener('online', () => sync(false, openSyncModal));
  window.addEventListener('popstate', route);
}

let idleTimer = null;
function resetIdleTimer() {
  if (idleTimer) clearTimeout(idleTimer);
  const mins = Number(CONFIG.IDLE_TIMEOUT_MIN) || 30;
  idleTimer = setTimeout(() => {
    if (!state.session) return;
    clearUserCache();
    state.session = null;
    state.cur = null;
    state.allTags = [];
    LS.set('session', null);
    applyRole(applyMode);
    setQ(getQ());
    say(`Tự động đăng xuất sau ${mins} phút không thao tác.`, 'info');
    route();
  }, mins * 60000);
}

function init() {
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
  bindEventsOnce();
  ['click', 'keydown', 'touchstart', 'pointerdown'].forEach(ev => window.addEventListener(ev, resetIdleTimer, { passive: true }));
  resetIdleTimer();
  setQ(getQ());
  applyRole(applyMode);
  sync(false, openSyncModal);
  pingServer();
  route();
}

init();
