import { $, esc, state, isBoss, can, tagLink, getQ, say, beep, parseQrParams } from './store.js';
import { run } from './api.js';

export function syncSelect(id) {
  const sel = $(id);
  if (!sel || !sel._csel) return;
  const { wrap, lbl, menu } = sel._csel;
  wrap.style.display = sel.style.display === 'none' ? 'none' : '';
  const curOpt = sel.options[sel.selectedIndex];
  lbl.textContent = curOpt ? curOpt.textContent : '';
  menu.innerHTML = Array.from(sel.options).map((o, i) =>
    `<div class="csel-opt ${i === sel.selectedIndex ? 'on' : ''}" data-v="${esc(o.value)}"><span>${esc(o.textContent)}</span>${i === sel.selectedIndex ? '<span>✓</span>' : ''}</div>`
  ).join('');
}

export function enhanceSelect(id) {
  const sel = $(id);
  if (!sel || sel._csel) return;
  const wrap = document.createElement('div');
  wrap.className = 'csel';
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'csel-btn';
  const lbl = document.createElement('span');
  const arr = document.createElement('span');
  arr.className = 'csel-arr';
  arr.textContent = '▾';
  btn.append(lbl, arr);
  const menu = document.createElement('div');
  menu.className = 'csel-menu';
  wrap.append(btn, menu);
  sel.parentNode.insertBefore(wrap, sel.nextSibling);
  sel.classList.add('csel-native');
  sel.style.position = 'absolute';
  sel.style.opacity = '0';
  sel.style.pointerEvents = 'none';
  sel.style.width = '1px';
  sel.style.height = '1px';
  sel._csel = { wrap, lbl, menu };
  btn.onclick = e => {
    e.stopPropagation();
    document.querySelectorAll('.csel.open').forEach(x => { if (x !== wrap) x.classList.remove('open'); });
    wrap.classList.toggle('open');
  };
  menu.onclick = e => {
    const opt = e.target.closest('.csel-opt');
    if (!opt) return;
    sel.value = opt.dataset.v;
    wrap.classList.remove('open');
    syncSelect(id);
    sel.dispatchEvent(new Event('change'));
  };
  syncSelect(id);
}

let qr = null;
function loadScanLib() {
  return new Promise((ok, no) => {
    if (window.Html5Qrcode) return ok();
    const s = document.createElement('script');
    s.src = './js/vendor/html5-qrcode.min.js';
    s.onload = ok;
    s.onerror = () => no(new Error('Không tải được thư viện quét (cần mạng lần đầu).'));
    document.head.appendChild(s);
  });
}

export async function scan(title, cb) {
  $('scanTitle').textContent = title;
  $('scanErr').textContent = '';
  $('scanBox').style.display = 'flex';
  try {
    await loadScanLib();
    qr = new window.Html5Qrcode('reader');
    await qr.start({ facingMode: 'environment' }, { fps: 10, qrbox: { width: 240, height: 240 } }, txt => { stopScan(); cb(txt); }, () => {});
  } catch (e) {
    $('scanErr').textContent = 'Không mở được camera: ' + (e.message || e);
  }
}

export function stopScan() {
  $('scanBox').style.display = 'none';
  if (qr) { const q = qr; qr = null; q.stop().then(() => q.clear()).catch(() => {}); }
}

export function parseTag(txt) {
  const p = parseQrParams(txt);
  if (p.tagId) return { id: p.tagId, proj: p.projId, sheetId: p.sheetId };
  return null;
}

export function openScanTag() {
  scan('Quét thẻ QR', txt => {
    const r = parseTag(txt);
    if (!r) { beep(false); return say('Mã QR không phải thẻ kiểm đếm.', 'err'); }
    beep(true);
    state.navigate(tagLink(r.id, r.proj));
  });
}

export function driveImgUrl(url) {
  const m = String(url || '').match(/(?:\/d\/|[?&]id=)([a-zA-Z0-9_-]{10,})/);
  return m ? `https://drive.google.com/thumbnail?id=${m[1]}&sz=w1200` : url;
}

export async function openLightbox(url, tagId, ref) {
  if (!url) return;
  $('photoModal').style.display = 'flex';
  if (String(url).startsWith('data:image/')) {
    $('pmImg').src = url;
    $('pmLink').style.display = 'none';
    return;
  }
  if (String(url).startsWith('drive:') && tagId) {
    $('pmImg').src = '';
    $('pmLink').style.display = 'none';
    try {
      const r = await run('getPhoto', tagId, ref || url);
      $('pmImg').src = r.dataUri;
    } catch (e) {
      $('photoModal').style.display = 'none';
      say(e.message || 'Không tải được ảnh.', 'err');
    }
    return;
  }
  $('pmLink').style.display = '';
  $('pmImg').src = driveImgUrl(url);
  $('pmLink').href = url;
}

export function openSyncModal() {
  const q = getQ();
  const curName = state.session ? state.session.name.toLowerCase() : '';
  $('syncCnt').textContent = q.length;
  $('syncBody').innerHTML = q.length ? q.map((item, idx) => {
    const otherOwner = item.userName && curName && item.userName.toLowerCase() !== curName;
    const otherSheet = item.sheetId && state.sheetId && item.sheetId !== state.sheetId;
    const lockedOwner = otherOwner || otherSheet;
    return `<div class="diff-item" style="display:flex;justify-content:space-between;align-items:center;gap:8px">
      <div style="min-width:0;flex:1">
        <b>${esc(item.p.tagId)}</b> <span class="hint">(${esc(item.p.action)}${item.userName ? ' · ' + esc(item.userName) : ''})</span>
        <div class="hint">SL: ${esc(item.p.fields.qty_counted || '-')} · Vị trí: ${esc(item.p.fields.location || '-')}</div>
        ${lockedOwner ? `<div class="hint" style="color:var(--warn)">🔒 Chờ tài khoản ${esc(item.userName || 'chủ phiên')} đăng nhập đúng file để đồng bộ</div>` : ''}
        ${item.err ? `<div class="hint" style="color:var(--bad)">${esc(item.err)}</div>` : ''}
      </div>
      <div style="display:flex;gap:5px;flex:0 0 auto">
        ${(!lockedOwner && (!item.conflict || can('approve_diff'))) ? `<button type="button" style="padding:4px 9px;font-size:11px;font-weight:600;color:var(--brand)" data-retryq="${idx}">${item.conflict ? 'Ghi đè' : 'Thử lại'}</button>` : ''}
        <button type="button" class="danger" style="padding:4px 8px;font-size:11px" data-delq="${idx}">Xóa</button>
      </div>
    </div>`;
  }).join('') : '<div class="hint">Không có thẻ nào đang chờ đồng bộ.</div>';
  $('syncModal').style.display = 'flex';
}
