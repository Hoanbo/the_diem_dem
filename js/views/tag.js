import { $, LS, FIELDS, MAX_OFFLINE_QUEUE, CONFIG, esc, state, isBoss, can, isPeriodLocked, normLoc, hasNum, assigned, isCounted, isLocked, tagLink, projLink, homeLink, getQ, setQ, say, beep } from '../store.js';
import { evalQtyExpression, calcVariance } from '../core.js';
import { run, ensureLogin, askLogin } from '../api.js';
import { openScanTag, openLightbox } from '../ui.js';

export const evalQty = evalQtyExpression;

export function onQtyInput() {
  const raw = $('qty_counted').value.trim(), v = evalQty(raw);
  $('calcInfo').textContent = (v !== '' && v !== null && /[+\-*/()xX×]/.test(raw))
    ? '= ' + v : (v === null ? 'Biểu thức không hợp lệ.' : 'Nhập thùng + lẻ: tự tính theo quy cách (vd 25pcs/1).');
  updateVariance();
}

export function onBoxInput() {
  const per = parseInt((($('packing').value || '').match(/(\d+)/) || [])[1], 10);
  if (!per) { $('calcInfo').textContent = 'Chưa có quy cách (vd 25pcs/1) nên không tự tính được.'; return; }
  const b = Number($('boxes').value) || 0, l = Number($('loose').value) || 0;
  $('qty_counted').value = b * per + l;
  $('calcInfo').textContent = `${b} × ${per} + ${l} = ${b * per + l}`;
  updateVariance();
}

export function updateVariance() {
  const el = $('varianceInfo');
  el.textContent = ''; el.style.color = '';
  if (!isBoss()) return;
  const cur = state.cur;
  if (cur && Number(cur.grp_tags || 1) >= 2) {
    el.textContent = `Nhóm có ${cur.grp_tags} thẻ — chênh lệch được tính theo tổng nhóm (không tính riêng từng thẻ).`;
    el.style.color = 'var(--muted)';
    return;
  }
  const sysVal = $('qty_system').value.trim(), cnt = evalQty($('qty_counted').value);
  if (sysVal === '' || cnt === '' || cnt === null || !hasNum(sysVal)) return;
  const diff = calcVariance(cnt, sysVal);
  if (diff === null) return;
  el.textContent = diff === 0 ? 'Đối chiếu thẻ này: Khớp (Chênh lệch: 0)' : `Đối chiếu thẻ này: Chênh lệch ${diff > 0 ? '+' : ''}${diff}`;
  el.style.color = diff === 0 ? 'var(--ok)' : 'var(--bad)';
}

function renderBanners(tag) {
  const b = [];
  if (!state.session) {
    b.push('<div class="banner" style="background:#f8fafc;border-color:#cbd5e1;color:#334155">👁 Chế độ chỉ xem (chưa đăng nhập). Bấm <b>🔑 Đăng nhập</b> ở góc trên để đếm hoặc chỉnh sửa thẻ.</div>');
  }
  if (isPeriodLocked()) {
    b.push(`<div class="banner" style="background:#fef2f2;border-color:#fca5a5;color:#991b1b">🔒 Kỳ kiểm kê ${esc(state.session.period || '')} đã khóa — chỉ xem, không thể lưu hay tải ảnh.</div>`);
  }
  if (isCounted(tag) && tag.loc_counted && normLoc(tag.loc_counted) !== normLoc(tag.location))
    b.push(`<div class="banner">⚠ Thẻ được đếm tại ${esc(tag.loc_counted)} nhưng vị trí hiện ghi là ${esc(tag.location)}.</div>`);
  if (tag.flag && isCounted(tag) && isBoss())
    b.push(`<div class="banner">⚠ ${esc(tag.flag)}: SUM đã chốt = ${esc(tag.qty_system)}, invent hiện tại = ${esc(tag.qty_invent)}. Chấp nhận số đã chốt hoặc bấm "Đếm lại".</div>`);
  if (isLocked(tag)) b.push(`<div class="banner lock">🔒 SUM đã chốt lúc ${esc(tag.sum_locked_at)}. Invent đổi sau đó sẽ không ghi đè.</div>`);
  if (tag.needsRecount || tag.needs2) {
    b.push(isBoss()
      ? `<div class="banner">${esc(tag.count2_state || 'Chờ đếm lần 2')}: cần người khác đếm lần 2.</div>`
      : '<div class="banner">Thẻ này cần đếm lại độc lập (không hiển thị số lần 1).</div>');
  } else if (tag.hidden1) {
    b.push('<div class="banner">🔒 Thẻ này đã được đếm — số lượng lần 1 đang được ẩn theo chế độ đếm mù (nhóm đang chờ đếm lần 2 / chờ duyệt). Đăng nhập tài khoản Giám sát để xem số chi tiết.</div>');
  } else if (isBoss() && tag.count2_state) {
    b.push(`<div class="banner">Trạng thái nhóm: <b>${esc(tag.count2_state)}</b></div>`);
  }
  $('banners').innerHTML = b.join('');
}

export function applyMode() {
  const cur = state.cur;
  if (!cur) return;
  const guest = !state.session;
  const boss = isBoss(), periodLocked = isPeriodLocked();
  const need2 = !guest && !!(cur.needsRecount || cur.needs2);
  const re2 = !guest && !boss && need2, has2 = cur.qty_count2 !== '' && cur.qty_count2 != null;
  const isOwn = state.session && String(cur.count1_by || '').trim() === state.session.name;
  const lockedBy2 = !can('approve_count2') && (need2 || cur.count2_state === 'Chờ Giám sát duyệt' || has2 || !!cur.approval_status);
  $('main').disabled = periodLocked || re2 || lockedBy2;
  FIELDS.forEach(f => {
    const el = $(f);
    if (el) el.readOnly = guest;
  });
  ['btnScanCode', 'btnLookup', 'boxes', 'loose'].forEach(id => {
    const el = $(id);
    if (el) el.disabled = guest || periodLocked || re2 || lockedBy2;
  });
  $('stickyBar').style.display = (state.tagId && !guest && !periodLocked && !re2 && !lockedBy2) ? 'flex' : 'none';
  ['photoIn', 'photoPickIn'].forEach(id => { if ($(id)) $(id).disabled = guest || periodLocked; });
  if ($('incidentPhotoBtns')) $('incidentPhotoBtns').style.display = (guest || periodLocked) ? 'none' : 'flex';
  const canEditProdPhoto = !guest && !periodLocked && can('approve_diff');
  ['prodPhotoCam', 'prodPhotoPick'].forEach(id => { if ($(id)) $(id).disabled = !canEditProdPhoto; });
  if ($('prodPhotoBtns')) $('prodPhotoBtns').style.display = canEditProdPhoto ? 'flex' : 'none';
  if ($('c2Save')) $('c2Save').disabled = guest || periodLocked;
  if ($('c2Accept')) $('c2Accept').disabled = guest || periodLocked;
  const order = JSON.parse(sessionStorage.getItem('order') || '[]');
  const idx = order.findIndex(x => x[0] === state.tagId);
  $('btnStickyNext').style.display = (idx >= 0 && idx < order.length - 1) ? '' : 'none';
  $('btnPrevTag').style.display = (idx > 0) ? '' : 'none';
  $('btnNextTag').style.display = (idx >= 0 && idx < order.length - 1) ? '' : 'none';
  const canRecount = !guest && !periodLocked && !lockedBy2 && isCounted(cur) && (can('recount_any') || (can('recount_own') && isOwn));
  $('btnRecount').style.display = canRecount ? '' : 'none';
  $('btnClear').style.display = (!guest && !periodLocked && can('clear_tag')) ? '' : 'none';
  $('sysBox').style.display = boss ? '' : 'none';
  const showIn = !guest && !periodLocked && (re2 || (boss && isCounted(cur) && !has2));
  $('c2Card').style.display = (!guest && (showIn || (boss && has2))) ? '' : 'none';
  $('c2In').style.display = showIn ? '' : 'none';
  $('c2Accept').style.display = (!periodLocked && can('approve_count2') && has2) ? '' : 'none';
  $('c2Info').textContent = boss
    ? `Lần 1: ${cur.qty_counted === '' ? '-' : cur.qty_counted} · Lần 2: ${has2 ? cur.qty_count2 + ' (' + (cur.count2_by || '?') + ')' : 'chưa có'} · Hệ thống: ${cur.qty_system === '' ? '-' : cur.qty_system}${cur.count2_state ? ' · ' + cur.count2_state : ''}`
    : 'Đếm độc lập, không xem số lần 1. Người đếm lần 1 không được tự đếm lần 2.';
  if ($('approveCard')) {
    $('approveCard').style.display = (!periodLocked && can('approve_diff') && isCounted(cur)) ? '' : 'none';
    if ($('approveStatus') && $('approveAdjQty')) {
      const toggleAdj = () => { $('approveAdjQty').style.display = $('approveStatus').value === 'Điều chỉnh' ? '' : 'none'; };
      $('approveStatus').onchange = toggleAdj;
      toggleAdj();
    }
    if ($('approveInfo')) {
      $('approveInfo').textContent = cur.approval_status
        ? `Hiện tại: ${cur.approval_status}${cur.adjusted_qty !== '' && cur.adjusted_qty != null ? ' (SL: ' + cur.adjusted_qty + ')' : ''}${cur.approved_by ? ' (' + cur.approved_by + ')' : ''}${cur.approval_reason ? ' — ' + cur.approval_reason : ''}`
        : 'Chọn trạng thái duyệt và nhập lý do bắt buộc.';
    }
  }
  if ($('btnReprint')) $('btnReprint').style.display = can('reprint_tag') ? '' : 'none';
  updateVariance();
}

const photoDataCache = new Map();
const prodPhotoCache = new Map();
const PROD_META_LS_KEY = 'prodMeta_v1';
const PROD_META_TTL_MS = 60 * 60 * 1000; // 1 giờ
let prodPhotoSeq = 0;
let photoSeq = 0;

function readProdMetaLS() {
  try { return JSON.parse(localStorage.getItem(PROD_META_LS_KEY) || '{}') || {}; }
  catch (e) { return {}; }
}
function saveProdMetaLS(code, entry) {
  if (!code || !entry) return;
  try {
    const store = readProdMetaLS();
    store[code] = { photoUrl: entry.photoUrl || '', specs: entry.specs || null, ts: Date.now() };
    const keys = Object.keys(store);
    if (keys.length > 300) {
      keys.sort((a, b) => (store[a].ts || 0) - (store[b].ts || 0)).slice(0, keys.length - 300).forEach(k => delete store[k]);
    }
    localStorage.setItem(PROD_META_LS_KEY, JSON.stringify(store));
  } catch (e) {}
}
function getProdMetaCached(code) {
  if (prodPhotoCache.has(code)) return prodPhotoCache.get(code);
  const store = readProdMetaLS();
  const hit = store[code];
  if (hit && (Date.now() - (hit.ts || 0)) < PROD_META_TTL_MS) {
    const entry = { photoUrl: hit.photoUrl || '', dataUri: '', specs: hit.specs || null };
    prodPhotoCache.set(code, entry);
    return entry;
  }
  return null;
}

export function parsePhotoRefs(raw) {
  return String(raw == null ? '' : raw).split(',').map(s => s.trim()).filter(Boolean);
}

export function setCachedProdPhoto(code, dataUri, photoUrl) {
  const k = String(code || '').trim().toUpperCase();
  if (!k) return;
  const prev = getProdMetaCached(k) || {};
  const entry = {
    photoUrl: photoUrl || prev.photoUrl || '',
    dataUri: dataUri || prev.dataUri || '',
    specs: prev.specs || null
  };
  prodPhotoCache.set(k, entry);
  saveProdMetaLS(k, entry);
}

function renderProductSpecs(specs) {
  const box = $('prodSpecInfo');
  if (!box) return;
  if (!specs) { box.style.display = 'none'; box.innerHTML = ''; return; }
  const chips = [];
  const uomTag = specs.uom ? ` (${specs.uom})` : '';
  if (specs.length != null && specs.width != null && specs.height != null) {
    chips.push(`📐 Dài: ${specs.length} m · Rộng: ${specs.width} m · Cao: ${specs.height} m${uomTag}`);
  }
  if (specs.weight != null) chips.push(`⚖️ Nặng: ${specs.weight} kg`);
  if (!chips.length) { box.style.display = 'none'; box.innerHTML = ''; return; }
  box.innerHTML = chips.map(c => `<span class="spec-chip">${esc(c)}</span>`).join('');
  box.style.display = '';
}

export async function loadProductPhoto(rawCode, preloaded) {
  const box = $('prodPhotoBox'), thumb = $('prodPhotoThumb');
  if (!box || !thumb) return;
  const mySeq = ++prodPhotoSeq;
  const code = String(rawCode || '').trim().toUpperCase();
  if (!code) {
    thumb.innerHTML = '<span class="hint" style="margin:0;font-size:12px;text-align:center">Chưa có mã sản phẩm</span>';
    thumb.onclick = null;
    renderProductSpecs(null);
    return;
  }
  const renderEntry = entry => {
    const src = (entry && (entry.dataUri || entry.photoUrl)) || '';
    if (src) {
      thumb.innerHTML = '';
      const img = document.createElement('img');
      img.src = src;
      img.alt = `Ảnh sản phẩm ${code}`;
      img.decoding = 'async';
      if (!src.startsWith('data:')) {
        img.onerror = async () => {
          if (mySeq !== prodPhotoSeq) return;
          try {
            const fb = await run('getProductPhoto', code, true);
            if (mySeq !== prodPhotoSeq) return;
            if (fb && fb.dataUri) {
              const cur = prodPhotoCache.get(code) || entry || {};
              cur.dataUri = fb.dataUri;
              prodPhotoCache.set(code, cur);
              img.onerror = null;
              img.src = fb.dataUri;
              thumb.onclick = () => openLightbox(fb.dataUri);
              return;
            }
          } catch (e) {}
          thumb.innerHTML = '<span class="hint" style="margin:0;font-size:12px;text-align:center">Chưa có ảnh sản phẩm</span>';
          thumb.onclick = null;
        };
      }
      thumb.appendChild(img);
      thumb.onclick = () => openLightbox(entry.dataUri || entry.photoUrl);
    } else {
      thumb.innerHTML = '<span class="hint" style="margin:0;font-size:12px;text-align:center">Chưa có ảnh sản phẩm</span>';
      thumb.onclick = null;
    }
    renderProductSpecs(entry ? entry.specs : null);
  };

  // 1. Dữ liệu đi kèm sẵn trong getTag() -> hiển thị tức thì (0 thêm lượt gọi API)
  if (preloaded && typeof preloaded === 'object' && preloaded.prodPhotoUrl) {
    const prev = getProdMetaCached(code) || {};
    const entry = {
      photoUrl: preloaded.prodPhotoUrl,
      dataUri: prev.dataUri || '',
      specs: preloaded.prodSpecs !== undefined ? preloaded.prodSpecs : (prev.specs || null)
    };
    prodPhotoCache.set(code, entry);
    saveProdMetaLS(code, entry);
    return renderEntry(entry);
  }
  if (preloaded && preloaded.prodSpecs) renderProductSpecs(preloaded.prodSpecs);

  // 2. Hit cache RAM / localStorage (1 giờ) -> hiện tức thì 0ms
  const cached = getProdMetaCached(code);
  if (cached) {
    if (preloaded && preloaded.prodSpecs !== undefined && !cached.specs) {
      cached.specs = preloaded.prodSpecs;
      saveProdMetaLS(code, cached);
    }
    return renderEntry(cached);
  }

  thumb.innerHTML = '<span class="hint" style="margin:0;font-size:12px">Đang tải ảnh...</span>';
  thumb.onclick = null;
  if (!(preloaded && preloaded.prodSpecs)) renderProductSpecs(null);
  try {
    const r = await run('getProductPhoto', code);
    if (mySeq !== prodPhotoSeq) return;
    if ($('item_code') && $('item_code').value.trim().toUpperCase() !== code) return;
    const entry = {
      photoUrl: (r && r.hasPhoto && r.photoUrl) ? r.photoUrl : '',
      dataUri: (r && r.hasPhoto && r.dataUri) ? r.dataUri : '',
      specs: (r && r.specs) ? r.specs : (preloaded ? (preloaded.prodSpecs || null) : null)
    };
    prodPhotoCache.set(code, entry);
    saveProdMetaLS(code, entry);
    renderEntry(entry);
  } catch (e) {
    if (mySeq !== prodPhotoSeq) return;
    thumb.innerHTML = '<span class="hint" style="margin:0;font-size:12px;text-align:center">Chưa có ảnh sản phẩm</span>';
    if (!(preloaded && preloaded.prodSpecs)) renderProductSpecs(null);
  }
}

export function showPhoto() {
  const mySeq = ++photoSeq;
  const myTag = state.tagId;
  const cur = state.cur;
  const refs = parsePhotoRefs(cur && cur.photo_url);
  const thumbs = $('photoThumbs'), linkEl = $('photoLink'), cntEl = $('photoCntHint');
  if (cntEl) cntEl.textContent = `(${refs.length}/3 ảnh)`;
  if (!thumbs) return;
  thumbs.innerHTML = '';
  if (!refs.length) {
    if (linkEl) linkEl.textContent = 'Chưa có ảnh sự cố.';
    return;
  }
  if (linkEl) linkEl.textContent = '';
  const canDel = !!(state.session && !isPeriodLocked() && can('upload_photo'));
  refs.forEach((ref, idx) => {
    const wrap = document.createElement('div');
    wrap.className = 'pthumb';
    wrap.title = 'Chạm để phóng to ảnh sự cố';
    const placeholder = document.createElement('span');
    placeholder.className = 'hint';
    placeholder.style.cssText = 'margin:0;font-size:11px';
    placeholder.textContent = `Ảnh ${idx + 1}...`;
    wrap.appendChild(placeholder);

    const cacheKey = `${myTag}|${ref}`;
    const applyImg = uri => {
      placeholder.remove();
      const img = document.createElement('img');
      img.src = uri;
      img.alt = `Ảnh sự cố ${idx + 1}`;
      wrap.insertBefore(img, wrap.firstChild);
      wrap.onclick = () => openLightbox(uri);
    };

    if (photoDataCache.has(cacheKey)) {
      applyImg(photoDataCache.get(cacheKey));
    } else if (ref.startsWith('drive:')) {
      wrap.onclick = () => openLightbox(ref, myTag, ref);
      run('getPhoto', myTag, ref).then(r => {
        if (mySeq !== photoSeq || state.tagId !== myTag) return;
        if (r && r.dataUri) {
          photoDataCache.set(cacheKey, r.dataUri);
          if (wrap.isConnected) applyImg(r.dataUri);
        }
      }).catch(() => { if (mySeq === photoSeq) placeholder.textContent = `Ảnh ${idx + 1}`; });
    } else {
      wrap.onclick = () => openLightbox(ref, myTag, ref);
      placeholder.textContent = `Ảnh ${idx + 1}`;
    }

    if (canDel) {
      const del = document.createElement('button');
      del.type = 'button';
      del.className = 'pthumb-del';
      del.textContent = '×';
      del.title = 'Xóa ảnh sự cố này';
      del.onclick = async ev => {
        ev.stopPropagation();
        if (!confirm('Xóa ảnh sự cố này khỏi thẻ?')) return;
        try {
          const r = await run('deletePhoto', { tagId: state.tagId, ref });
          state.cur.photo_url = r.url || '';
          photoDataCache.delete(cacheKey);
          showPhoto();
          beep(true);
          say('Đã xóa ảnh sự cố.', 'ok');
        } catch (e) { beep(false); say(e.message || e, 'err'); }
      };
      wrap.appendChild(del);
    }
    thumbs.appendChild(wrap);
  });
}

export function fill(tag, projectLabel, prodMeta) {
  state.cur = tag;
  if (projectLabel) tag.projectLabel = projectLabel;
  const pl = tag.projectLabel || tag.project || '';
  $('title').textContent = 'Thẻ ' + state.tagId;
  FIELDS.forEach(f => { $(f).value = tag[f] == null ? '' : tag[f]; });
  if ($('qty_counted')) {
    $('qty_counted').placeholder = tag.hidden1
      ? 'Đã đếm (đang ẩn số lần 1 — đếm mù)'
      : 'vd 120 hoặc 25*4+10';
  }
  $('boxes').value = ''; $('loose').value = '';
  const as = assigned(tag);
  $('chip').style.display = '';
  $('chip').textContent = pl ? pl + ' · ' + (as ? 'Đã gán' : 'Trống') : (as ? 'Đã gán' : 'Thẻ trống');
  $('chip').className = 'chip ' + (as ? 'ok' : 'empty');
  $('meta').textContent = tag.updated_at ? `🕒 Đếm/sửa gần nhất: ${tag.updated_by} · ${tag.updated_at}` : '🕒 Chưa có ai đếm/sửa thẻ này';
  const ex = [];
  if (tag.last_count_date) ex.push(tag.last_count_date);
  if (tag.note) ex.push('có ghi chú');
  const phCnt = parsePhotoRefs(tag.photo_url).length;
  if (phCnt) ex.push(`${phCnt} ảnh sự cố`);
  if ($('extraHint')) $('extraHint').textContent = ex.join(' · ');
  $('lookupInfo').textContent = ''; $('locInfo').textContent = '';
  const parts = [];
  if (isCounted(tag) && tag.loc_counted) parts.push(`Đếm tại: ${tag.loc_counted}`);
  if (isBoss() && isLocked(tag) && tag.qty_invent !== '' && tag.qty_invent != null) parts.push(`SUM invent hiện tại: ${tag.qty_invent}`);
  $('sumInfo').textContent = parts.join(' | ');
  $('backLink').href = projLink(tag.project || 'ALL');
  $('backLink').textContent = '← Danh sách thẻ' + (pl ? ' ' + pl : '');
  renderBanners(tag); showPhoto(); loadProductPhoto(tag.item_code, prodMeta); applyMode();
}

export function renderHistory(h) {
  if ($('histTitle')) $('histTitle').textContent = `🕒 Lịch sử gần đây (${(h && h.length) || 0})`;
  $('hist').innerHTML = (h && h.length)
    ? h.map(r => `<div>${esc(r[0])} - <b>${esc(r[2])}</b> (${esc(r[3])})<br>${esc(r[4])}: ${esc(r[5])} → ${esc(r[6])}</div>`).join('')
    : 'Chưa có lịch sử.';
}

export function renderOthers(list) {
  const card = $('othersCard');
  if (!list || !list.length) { card.style.display = 'none'; return; }
  card.style.display = '';
  if ($('othersTitle')) $('othersTitle').textContent = `📍 Các vị trí khác của mã này (${list.length})`;
  const boss = isBoss(), curLoc = normLoc($('location').value);
  const num = v => (v === '' || v == null || Number.isNaN(Number(v))) ? 0 : Number(v);
  const totInv = list.reduce((s, x) => s + num(x.qty), 0), totTags = list.reduce((s, x) => s + (x.tags || 0), 0);
  const totCnt = list.reduce((s, x) => s + num(x.counted), 0), totN = list.reduce((s, x) => s + (x.nCounted || 0), 0);
  const inInvent = list.filter(x => !x.noInvent);
  $('othersSummary').textContent = `Mã này có trong invent ở ${inInvent.length} vị trí: ` + (inInvent.map(x => x.loc).join(', ') || '(không có)') +
    (list.length > inInvent.length ? `. Có thẻ ở ${list.length - inInvent.length} vị trí không còn trong invent.` : '.');
  $('othersTable').innerHTML = '<tr><th>Vị trí</th><th class="num">Invent</th><th class="num">Thẻ</th><th class="num">Đã đếm</th></tr>' +
    list.map(x => {
      const isCur = curLoc && normLoc(x.loc) === curLoc;
      const c = x.nCounted ? `${esc(x.counted)} (${x.nCounted}/${x.tags} thẻ)` : '-';
      return `<tr class="pick ${isCur ? 'cur' : ''}" data-loc="${esc(x.loc)}"><td>${esc(x.loc)}${isCur ? ' ◄' : ''}${x.noInvent ? '<br><span class="hint">không có trong invent</span>' : ''}</td>
        <td class="num">${boss && x.qty !== '' ? esc(x.qty) : '-'}</td><td class="num">${x.tags}</td><td class="num">${c}</td></tr>`;
    }).join('') +
    `<tr><td><b>Tổng (${list.length} vị trí)</b></td><td class="num"><b>${boss ? totInv : '-'}</b></td><td class="num"><b>${totTags}</b></td><td class="num"><b>${totN ? totCnt + ' (' + totN + '/' + totTags + ' thẻ)' : '-'}</b></td></tr>`;
  $('othersTable').querySelectorAll('tr.pick').forEach(tr => {
    tr.onclick = () => {
      const loc = tr.dataset.loc;
      const picked = list.find(x => x.loc === loc);
      if (!picked || !picked.tags) {
        return say(`Vị trí ${loc} chưa có thẻ kiểm đếm nào (chỉ có trong tồn kho).`, 'info');
      }
      const ids = Array.isArray(picked.tagIds) ? picked.tagIds : [];
      if (ids.length === 1) {
        if (ids[0] === state.tagId) {
          return say(`Bạn đang xem đúng thẻ duy nhất tại vị trí ${loc}.`, 'info');
        }
        return state.navigate(tagLink(ids[0]));
      }
      // Mở danh sách thẻ lọc trực tiếp theo vị trí đó (không sửa tên vị trí của thẻ hiện tại)
      state.presetFlt = 'all';
      state.presetQ = loc;
      state.navigate(projLink((state.cur && state.cur.project) || 'ALL'));
    };
  });
}

export async function loadOthers() {
  const code = $('item_code').value.trim();
  if (!code) return renderOthers([]);
  try { renderOthers(await run('codeLocations', code, $('location').value.trim(), state.cur ? state.cur.project : '')); }
  catch (e) { renderOthers([]); }
}

export async function lookup() {
  const code = $('item_code').value.trim();
  if (!code) return;
  $('lookupInfo').textContent = 'Đang tra...';
  try {
    const cur = state.cur;
    const r = await run('lookupItem', code, $('location').value.trim(), cur ? cur.project : '');
    if (!r.found) {
      $('lookupInfo').textContent = 'Không thấy mã trong dữ liệu dự án ' + ((cur && cur.projectLabel) || '') + '.';
      return renderOthers(r.others || []);
    }
    if (!$('item_name').value || (r.name && $('item_name').value !== r.name && confirm('Thay tên SP bằng: ' + r.name + '?'))) $('item_name').value = r.name;
    const keepLocked = isLocked(cur) && cur && normLoc(cur.location) === normLoc($('location').value) && String(cur.item_code || '').trim() === code;
    const boss = isBoss();
    const n = (r.others || []).length;
    if (!boss) {
      $('lookupInfo').textContent = n > 1
        ? `Tìm thấy mã hàng (có ở ${n} vị trí). Chọn đúng vị trí bên dưới.`
        : 'Đã tìm thấy mã hàng.';
    } else if (r.exact) {
      if (!keepLocked) $('qty_system').value = r.qty;
      $('lookupInfo').textContent = keepLocked ? `Khớp vị trí. SUM đã chốt giữ nguyên (invent hiện tại: ${r.qty}).` : `Khớp vị trí: SL hệ thống = ${r.qty}`;
    } else {
      $('lookupInfo').textContent = n > 1
        ? `Mã này có ở ${n} vị trí. Chọn đúng vị trí bên dưới.`
        : (r.locations ? `Có ở: ${r.locations}. Nhập đúng vị trí để tiếp tục.` : 'Chọn đúng vị trí bên dưới.');
      if (!keepLocked && r.qty !== undefined) $('qty_system').value = r.qty;
    }
    renderOthers(r.others || []); loadProductPhoto(code); updateVariance();
  } catch (e) { $('lookupInfo').textContent = 'Lỗi tra cứu: ' + (e.message || e); }
}

export function formFields() { return Object.fromEntries(FIELDS.map(k => [k, $(k).value.trim()])); }

function goNext() {
  const order = JSON.parse(sessionStorage.getItem('order') || '[]');
  const i = order.findIndex(x => x[0] === state.tagId);
  if (i >= 0) {
    order[i][1] = 1;
    sessionStorage.setItem('order', JSON.stringify(order));
    for (let k = i + 1; k < order.length; k++) if (!order[k][1] && order[k][2]) { state.navigate(tagLink(order[k][0])); return; }
    say('Đã hết thẻ cần đếm trong danh sách.', 'ok');
    setTimeout(() => { state.navigate(projLink((state.cur && state.cur.project) || 'ALL')); }, 700);
    return;
  }
  openScanTag();
}

export function stepTag(dir) {
  const order = JSON.parse(sessionStorage.getItem('order') || '[]');
  const i = order.findIndex(x => x[0] === state.tagId);
  if (i >= 0 && order[i + dir]) state.navigate(tagLink(order[i + dir][0]));
}

export async function doSave(fields, action, forceNext, reason) {
  const cur = state.cur;
  if (!cur) return say('Chưa tải được dữ liệu thẻ.', 'err');
  if (!(await ensureLogin())) return say('Cần đăng nhập PIN để lưu.', 'err');
  const btns = ['btnSave', 'btnClear', 'btnRecount', 'btnStickySave', 'btnStickyNext'];
  btns.forEach(id => { if ($(id)) $(id).disabled = true; });
  let retry = false;
  const p = { tagId: state.tagId, version: cur.version, fields, action, reason: reason || '' };
  try {
    const r = await run('saveTag', p);
    if (r.conflict) {
      beep(false);
      if (isBoss()) { fill(r.tag); renderHistory(r.history); }
      say(isBoss() ? 'Dữ liệu vừa bị người khác đổi. Đã tải lại bản mới.' : 'Thẻ vừa có người khác cập nhật. Vui lòng báo Giám sát kiểm tra.', 'err');
    }
    else if (!r.ok) { beep(false); say(r.error || 'Lỗi không rõ', 'err'); }
    else {
      beep(true); fill(r.tag); renderHistory(r.history);
      say(r.message || (r.nochange ? 'Không thay đổi.' : 'Đã lưu.'), 'ok');
      if ((forceNext || ($('quick').checked && fields.qty_counted !== '')) && action !== 'GỠ THẺ') { setTimeout(goNext, 350); return; }
    }
    loadOthers();
  } catch (e) {
    if (e.needLogin) retry = true;
    else if (e.offline && ['SỬA', 'CHUYỂN VỊ TRÍ'].includes(action)) {
      const q = getQ();
      if (q.length >= MAX_OFFLINE_QUEUE) {
        beep(false);
        return say(`Hàng đợi offline đã đầy (${MAX_OFFLINE_QUEUE} thẻ). Vui lòng kết nối mạng và đồng bộ trước khi đếm tiếp.`, 'err');
      }
      const safeFields = Object.assign({}, fields);
      delete safeFields.qty_system;
      q.push({
        userName: state.session ? state.session.name : '',
        sheetId: state.sheetId,
        p: { tagId: state.tagId, version: cur.version, fields: safeFields, action, reason: reason || '' },
        at: Date.now()
      });
      if (!setQ(q)) { beep(false); return say('Bộ nhớ trình duyệt đã đầy, không thể lưu tạm thêm.', 'err'); }
      Object.assign(cur, fields); cur.hidden1 = false; beep(true);
      say('Mất mạng: đã lưu tạm trên máy, sẽ đồng bộ khi có mạng.', 'ok');
      if ((forceNext || ($('quick').checked && fields.qty_counted !== ''))) setTimeout(goNext, 450);
    } else { beep(false); say('Lỗi: ' + (e.message || e), 'err'); }
  } finally { btns.forEach(id => { if ($(id)) $(id).disabled = false; }); }
  if (retry) { say('Phiên hết hạn, nhập lại PIN.', 'err'); if (await askLogin()) doSave(fields, action, forceNext, reason); }
}

export function save(forceNext) {
  const cur = state.cur, fields = formFields(), v = evalQty(fields.qty_counted);
  if (v === null) { beep(false); return say('Số lượng thực tế không hợp lệ.', 'err'); }
  fields.qty_counted = v === '' ? '' : String(v);
  const wasCounted = isCounted(cur);
  const cntChanged = cur && String(cur.qty_counted ?? '') !== String(fields.qty_counted);
  const codeChanged = cur && String(cur.item_code || '').trim() !== String(fields.item_code || '').trim();
  const locChanged = cur && normLoc(cur.location) !== normLoc(fields.location);
  if (wasCounted && (cntChanged || codeChanged || locChanged)) {
    const reason = prompt('Thay đổi số lượng / mã hàng / vị trí trên thẻ đã đếm yêu cầu nhập lý do (bắt buộc):', '');
    if (reason === null) return;
    if (!reason.trim()) return say('Bắt buộc nhập lý do khi sửa thẻ đã đếm.', 'err');
    return doSave(fields, 'ĐẾM LẠI', forceNext, reason.trim());
  }
  if (cur && cur.item_code && cur.location && fields.location && locChanged) {
    if (!confirm(`Pallet này trước ở ${cur.location}, bạn đang ở ${fields.location}. Xác nhận chuyển?`)) return;
    return doSave(fields, 'CHUYỂN VỊ TRÍ', forceNext);
  }
  doSave(fields, 'SỬA', forceNext);
}

export async function saveC2(accept) {
  if (!(await ensureLogin())) return;
  const v = accept ? null : evalQty($('c2q').value);
  if (!accept && (v === '' || v === null)) return say('Nhập số đếm lần 2 hợp lệ.', 'err');
  let reason = '';
  if (accept) {
    const rIn = prompt('Chấp nhận số đếm lần 2 làm kết quả chính thức.\nNhập lý do / ghi chú duyệt (có thể để trống nếu trong ngưỡng):', '');
    if (rIn === null) return;
    reason = rIn.trim();
  }
  try {
    const r = await run('saveCount2', { tagId: state.tagId, value: v, accept, reason });
    fill(r.tag, state.cur && state.cur.projectLabel); renderHistory(r.history); $('c2q').value = '';
    beep(true); say(r.message || (accept ? 'Đã chấp nhận số đếm lần 2.' : 'Đã lưu số đếm lần 2.'), 'ok');
  } catch (e) { beep(false); say(e.message || e, 'err'); }
}

export async function doApproveDiff() {
  if (!(await ensureLogin())) return;
  const status = $('approveStatus') ? $('approveStatus').value : 'Đã duyệt';
  const reason = $('approveReason') ? $('approveReason').value.trim() : '';
  if (!reason) return say('Bắt buộc nhập lý do khi duyệt / điều chỉnh.', 'err');
  const payload = { tagId: state.tagId, status, reason };
  if (status === 'Điều chỉnh') {
    const adjRaw = $('approveAdjQty') ? $('approveAdjQty').value.trim() : '';
    const adjVal = evalQty(adjRaw);
    if (adjVal === '' || adjVal === null) return say('Trạng thái Điều chỉnh bắt buộc nhập số lượng điều chỉnh hợp lệ.', 'err');
    payload.adjusted_qty = adjVal;
  }
  try {
    const r = await run('approveDiff', payload);
    fill(r.tag, state.cur && state.cur.projectLabel); renderHistory(r.history);
    if ($('approveReason')) $('approveReason').value = '';
    if ($('approveAdjQty')) $('approveAdjQty').value = '';
    beep(true); say('Đã lưu trạng thái duyệt: ' + status + '.', 'ok');
  } catch (e) { beep(false); say(e.message || e, 'err'); }
}

export async function doReprintTag() {
  if (!(await ensureLogin())) return;
  const reason = prompt('In lại thẻ ' + state.tagId + ' (giữ nguyên mã cũ).\nNhập lý do (VD: Thẻ rách / mất):');
  if (reason === null) return;
  try {
    const r = await run('reprintTag', state.tagId, reason.trim());
    beep(true); say(r.message || 'Đã tạo bản in lại trên sheet In_QR.', 'ok');
  } catch (e) { beep(false); say(e.message || e, 'err'); }
}

export function resizeImg(file, maxPxOverride, qualityOverride) {
  return new Promise((ok, no) => {
    const img = new Image();
    img.onload = () => {
      const maxPx = maxPxOverride || CONFIG.MAX_IMAGE_PX || 1280;
      const s = Math.min(1, maxPx / Math.max(img.width, img.height)), c = document.createElement('canvas');
      c.width = Math.round(img.width * s); c.height = Math.round(img.height * s);
      c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
      ok(c.toDataURL('image/jpeg', qualityOverride || CONFIG.IMAGE_QUALITY || 0.7).split(',')[1]);
    };
    img.onerror = () => no(new Error('Không đọc được ảnh.')); img.src = URL.createObjectURL(file);
  });
}

export async function initTag() {
  state.cur = null;
  const reqTagId = state.tagId;
  prodPhotoSeq++;
  photoSeq++;
  $('title').textContent = 'Thẻ ' + reqTagId;
  $('backLink').href = homeLink();
  $('tagView').style.display = '';
  $('quick').checked = LS.get('quick', false);
  $('banners').innerHTML = '';
  $('hist').innerHTML = '<div class="skel" style="height:48px"></div>';
  FIELDS.forEach(f => { if ($(f)) $(f).value = ''; });
  if ($('prodPhotoThumb')) {
    $('prodPhotoThumb').innerHTML = '<span class="hint" style="margin:0;font-size:12px">Đang tải...</span>';
    $('prodPhotoThumb').onclick = null;
  }
  renderProductSpecs(null);
  if ($('photoThumbs')) $('photoThumbs').innerHTML = '';
  if ($('photoLink')) $('photoLink').textContent = '';
  if ($('othersCard')) $('othersCard').style.display = 'none';
  try {
    const r = await run('getTag', reqTagId);
    if (state.tagId !== reqTagId) return;
    if (!r.exists) { say('Không có thẻ ' + reqTagId, 'err'); $('tagView').style.display = 'none'; $('stickyBar').style.display = 'none'; return; }
    fill(r.tag, r.projectLabel, { prodPhotoUrl: r.prodPhotoUrl || '', prodSpecs: r.prodSpecs || null }); renderHistory(r.history); loadOthers();
    run('getLocations', r.tag.project).then(locs => {
      if (state.tagId !== reqTagId) return;
      state.locSuggestions = locs || [];
      const dl = $('locList');
      if (dl) dl.innerHTML = state.locSuggestions.map(l => `<option value="${esc(l)}">`).join('');
    }).catch(() => {});
  } catch (e) {
    if (e.needLogin) {
      if (await askLogin()) return initTag();
      $('tagView').style.display = 'none';
      return;
    }
    say(e.message || e, 'err');
  }
}
