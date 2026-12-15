import { ROLE_LABELS, hasPermission, normalizeLocation, buildQrLink, parseQrParams, partitionOfflineQueue } from './core.js';
import { CONFIG } from './config.js';

export { ROLE_LABELS, hasPermission, normalizeLocation, buildQrLink, parseQrParams, partitionOfflineQueue, CONFIG };
export const FE_VERSION = CONFIG.FE_VERSION || '2.1.0';

export const MAX_OFFLINE_QUEUE = CONFIG.MAX_OFFLINE_QUEUE || 50;

export const LS = {
  get: (k, d) => { try { const v = JSON.parse(localStorage.getItem(k)); return v === null || v === undefined ? d : v; } catch (e) { return d; } },
  set: (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } }
};

export const API_URL = (() => {
  const p = new URLSearchParams(location.search).get('api');
  if (p) return p;
  if (location.port === '3001' || LS.get('useNodeApi', false)) return location.origin + '/exec';
  return CONFIG.API_URL || '';
})();
export const IS_NODE_API = !API_URL.includes('script.google.com');
export const FIELDS = ['location', 'item_code', 'item_name', 'packing', 'qty_system', 'qty_counted', 'last_count_date', 'note'];

export const $ = id => document.getElementById(id);
export const cleanId = v => String(v || '').replace(/[^A-Za-z0-9_-]/g, '');

export const state = {
  sheetId: (() => {
    const parsed = parseQrParams(location.search);
    if (parsed.sheetId) { LS.set('sheetId', parsed.sheetId); return parsed.sheetId; }
    return cleanId(LS.get('sheetId', '')) || cleanId(CONFIG.DEFAULT_SHEET_ID || '');
  })(),
  tagId: '',
  projId: '',
  isDash: false,
  cur: null,
  allTags: [],
  locSuggestions: [],
  presetQ: '',
  presetFlt: '',
  serverVersion: '',
  periodCode: '',
  periodStatus: '',
  session: LS.get('session', null),
  device: (() => {
    let d = LS.get('device', '');
    if (!d) { d = Math.random().toString(36).slice(2) + Date.now().toString(36); LS.set('device', d); }
    return d;
  })(),
  navigate: () => {},
  route: () => {}
};

export const can = perm => {
  if (!state.session) return false;
  if (Array.isArray(state.session.permissions)) return state.session.permissions.includes(perm);
  // TODO: đồng bộ bỏ fallback khi mọi bản BE đều trả mảng permissions lúc đăng nhập
  return hasPermission(state.session.role, perm);
};
export const isBoss = () => can('view_system');
export const isAdmin = () => can('manage_users');
export const isPeriodLocked = () => {
  const st = state.periodStatus || (state.session && state.session.periodStatus) || '';
  return String(st).trim().toLowerCase() === 'đã khóa';
};
export const baseUrl = () => location.origin + location.pathname;
export const pq = () => (state.sheetId ? 'p=' + encodeURIComponent(state.sheetId) : '');
export const tagLink = (id, proj) => buildQrLink(baseUrl(), state.sheetId, proj || '', id);
export const projLink = c => buildQrLink(baseUrl(), state.sheetId, c, '');
export const homeLink = () => baseUrl() + (state.sheetId ? '?' + pq() : '');

export const cacheKey = (fn, args) => {
  const u = state.session ? state.session.name : 'anon';
  const r = state.session ? state.session.role : 'NONE';
  return `c:${state.sheetId}:${u}:${r}:${fn}:${JSON.stringify(args)}`;
};
export const getCached = (fn, ...args) => LS.get(cacheKey(fn, args), null);

export function clearUserCache() {
  try {
    const keys = [];
    for (let i = 0; i < localStorage.length; i++) {
      const k = localStorage.key(i);
      if (k && k.startsWith('c:')) keys.push(k);
    }
    keys.forEach(k => localStorage.removeItem(k));
    sessionStorage.removeItem('order');
  } catch (e) {}
}

export const getQ = () => LS.get('queue', []);
export const setQ = q => {
  const ok = LS.set('queue', q);
  const n = q.length, c = $('sync');
  if (c) {
    c.style.display = n ? '' : 'none';
    if (n) {
      const part = partitionOfflineQueue(q, state.session ? state.session.name : '', state.sheetId);
      if (part.mine.length && part.others.length) {
        c.textContent = `${part.mine.length} chờ · ${part.others.length} của ${part.otherOwners[0] || 'người khác'}`;
      } else if (part.others.length && !part.mine.length) {
        c.textContent = `${part.others.length} thẻ chờ của ${part.otherOwners[0] || 'người khác'}`;
      } else {
        c.textContent = n + ' thẻ chờ đồng bộ';
      }
    }
  }
  return ok;
};

export const esc = s => { const d = document.createElement('div'); d.textContent = s == null ? '' : s; return d.innerHTML; };
export const localToday = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
export const normLoc = normalizeLocation;
export const hasNum = v => v !== '' && v != null && !Number.isNaN(Number(String(v).replace(/,/g, '')));
export const assigned = t => !!(t.location || t.item_code);
export const counted = t => hasNum(t.qty_counted) || !!t.hidden1;
export const isCounted = t => !!t && counted(t);
export const isLocked = t => isCounted(t) && !!t.sum_locked_at;

export function say(text, type) {
  const m = $('msg');
  if (!m) return;
  m.textContent = text;
  m.className = 'msg ' + type;
  m.style.display = 'block';
  if (type === 'ok') setTimeout(() => { m.style.display = 'none'; }, 3500);
}

let audioCtx = null;
export function beep(ok = true) {
  try {
    if (typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function') {
      navigator.vibrate(ok ? 35 : [40, 40, 40]);
    }
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return;
    if (!audioCtx) audioCtx = new Ctx();
    const o = audioCtx.createOscillator(), g = audioCtx.createGain();
    o.type = 'sine';
    o.frequency.value = ok ? 880 : 320;
    g.gain.setValueAtTime(0.06, audioCtx.currentTime);
    g.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + (ok ? 0.09 : 0.18));
    o.connect(g); g.connect(audioCtx.destination);
    o.start(); o.stop(audioCtx.currentTime + (ok ? 0.09 : 0.18));
  } catch (e) {}
}

export const skelCards = n => Array.from({ length: n }, () => '<div class="card"><div class="skel" style="height:22px;width:45%"></div><div class="skel" style="height:36px;margin-top:10px"></div></div>').join('');
export const skelRows = n => Array.from({ length: n }, () => '<tr><td colspan="4"><div class="skel" style="height:28px;margin:4px 0"></div></td></tr>').join('');
