/**
 * Hàm thuần nghiệp vụ dùng chung (FE & Unit Test).
 * Mọi quy tắc chuẩn hóa vị trí, chênh lệch, nhóm, đếm lần 2, phân quyền và parse QR
 * đều tập trung tại đây để đồng bộ với Apps Script (BE).
 */

export const ROLES = {
  COUNTER: 'COUNTER',
  SUPERVISOR: 'SUPERVISOR',
  ADMIN: 'ADMIN'
};

export const ROLE_LABELS = {
  COUNTER: 'Nhân viên',
  SUPERVISOR: 'Giám sát',
  ADMIN: 'Quản trị'
};

/**
 * Ma trận phân quyền duy nhất (đồng bộ với BE).
 */
export const PERMISSIONS = {
  COUNTER: [
    'view_tag',
    'save_tag',
    'upload_photo',
    'recount_own',
    'count2_other'
  ],
  SUPERVISOR: [
    'view_tag',
    'save_tag',
    'upload_photo',
    'recount_own',
    'count2_other',
    'view_system',
    'view_dashboard',
    'approve_count2',
    'approve_diff',
    'export_excel',
    'clear_tag',
    'recount_any',
    'reprint_tag'
  ],
  ADMIN: [
    'view_tag',
    'save_tag',
    'upload_photo',
    'recount_own',
    'count2_other',
    'view_system',
    'view_dashboard',
    'approve_count2',
    'approve_diff',
    'export_excel',
    'clear_tag',
    'recount_any',
    'reprint_tag',
    'manage_users',
    'lock_sum',
    'reset_tag_numbers',
    'manage_projects',
    'create_tags',
    'lock_period',
    'new_period'
  ]
};

export function hasPermission(role, perm) {
  const r = String(role || '').toUpperCase();
  const list = PERMISSIONS[r];
  return Array.isArray(list) && list.includes(perm);
}

/**
 * Chuẩn hóa mã vị trí:
 * - Bỏ khoảng trắng đầu/cuối, viết hoa
 * - Chuẩn hóa mọi loại dấu gạch (–, —, _, /) và khoảng trắng quanh gạch về dấu '-'
 * - Bỏ tiền tố 'R' đứng trước chữ số (R04-A-01 -> 04-A-01)
 */
export function normalizeLocation(s) {
  return String(s == null ? '' : s)
    .trim()
    .toUpperCase()
    .replace(/[\u2013\u2014_\/]+/g, '-')
    .replace(/\s*-\s*/g, '-')
    .replace(/\s+/g, '-')
    .replace(/-+/g, '-')
    .replace(/^-|-$/g, '')
    .replace(/^R(?=\d)/, '');
}

export function toNumber(v) {
  if (v === '' || v == null) return null;
  const n = Number(String(v).replace(/,/g, '').trim());
  return Number.isFinite(n) ? n : null;
}

/**
 * Quy ước duy nhất: Chênh lệch = Thực tế - SUM.
 * Dương = Thừa, âm = Thiếu, 0 = Khớp.
 */
export function calcVariance(counted, sum) {
  const c = toNumber(counted);
  const s = toNumber(sum);
  if (c === null || s === null) return null;
  return Math.round((c - s) * 1000) / 1000;
}

/**
 * Cần đếm lần 2 khi |lệch| > max(tolPct% * |SUM|, tolAbs).
 * Mặc định: tolPct = 2, tolAbs = 1 đơn vị.
 */
export function needsCount2(counted, sum, tolPct = 2, tolAbs = 1) {
  const d = calcVariance(counted, sum);
  if (d === null) return false;
  const s = Math.abs(toNumber(sum));
  const threshold = Math.max((s * Number(tolPct || 0)) / 100, Number(tolAbs || 0));
  return Math.abs(d) > threshold;
}

/**
 * Đánh giá kết quả theo NHÓM (Dự án + Vị trí + Mã hàng).
 * - Nếu nhóm có >= 2 thẻ: ở cấp thẻ chỉ báo "Đã đếm" / "Đang đếm dở",
 *   không kết luận Khớp/Lệch riêng từng thẻ.
 * - So sánh tổng đếm nhóm với SUM nhóm.
 */
export function evaluateGroup(tags, sum) {
  const list = Array.isArray(tags) ? tags : [];
  const totalTags = list.length;
  let countedTags = 0;
  let totalCounted = 0;
  for (const t of list) {
    const c = toNumber(t && t.qty_counted);
    if (c !== null) {
      countedTags++;
      totalCounted += c;
    }
  }
  const s = toNumber(sum);
  if (totalTags === 0) return { totalTags: 0, countedTags: 0, totalCounted: 0, variance: null, status: 'Chưa có thẻ', isMultiTag: false };
  if (countedTags === 0) return { totalTags, countedTags: 0, totalCounted: 0, variance: null, status: 'Chưa kiểm', isMultiTag: totalTags >= 2 };
  if (countedTags < totalTags) return { totalTags, countedTags, totalCounted, variance: null, status: 'Đang đếm dở', isMultiTag: totalTags >= 2 };
  if (s === null) return { totalTags, countedTags, totalCounted, variance: null, status: 'Ngoài invent', isMultiTag: totalTags >= 2 };
  const variance = calcVariance(totalCounted, s);
  const status = variance === 0 ? 'OK' : (variance > 0 ? 'Lệch dương' : 'Lệch âm');
  return { totalTags, countedTags, totalCounted, variance, status, isMultiTag: totalTags >= 2 };
}

/**
 * Đánh giá nhãn hiển thị cấp thẻ:
 * Nếu nhóm có từ 2 thẻ trở lên -> không hiển thị Khớp/Lệch riêng từng thẻ.
 */
export function cardStatusLabel(tag, canViewSystem) {
  if (!tag) return '';
  if (tag.needs2) return 'Đếm lần 2';
  const c = toNumber(tag.qty_counted);
  const isCnt = c !== null || !!tag.hidden1;
  if (!isCnt) return '';
  const grpTags = Number(tag.grp_tags || 1);
  const grpCounted = Number(tag.grp_counted || 0);
  if (grpTags >= 2) {
    return grpCounted >= grpTags ? 'Đã đếm (nhóm đủ)' : `Đã đếm (${grpCounted}/${grpTags} thẻ)`;
  }
  if (canViewSystem && tag.variance !== '' && tag.variance != null) {
    const v = Number(tag.variance);
    return v === 0 ? 'Khớp' : `${v > 0 ? '+' : ''}${v}`;
  }
  return 'Đã đếm';
}

/**
 * Parse link QR chuẩn: ?p=<fileId>&j=<mã dự án>&t=<mã thẻ>
 * Tương thích ngược:
 * - Thiếu t -> mở danh sách dự án j
 * - Thiếu j -> suy ra từ tiền tố mã thẻ (VD: POSM-00012 -> POSM)
 * - Chấp nhận cả URL đầy đủ, query string, hoặc chỉ mã thẻ trần (POSM-00012)
 */
export function parseQrParams(input) {
  const raw = String(input == null ? '' : input).trim();
  if (!raw) return { sheetId: '', projId: '', tagId: '', isDash: false };

  let search = '';
  if (raw.includes('?')) {
    search = raw.slice(raw.indexOf('?'));
  } else if (/^[a-z0-9]+=/.test(raw)) {
    search = '?' + raw;
  } else {
    const m = raw.toUpperCase().match(/^([A-Z0-9]+)-(\d+)$/);
    if (m) return { sheetId: '', projId: m[1], tagId: m[0], isDash: false };
    return { sheetId: '', projId: '', tagId: '', isDash: false };
  }

  const sp = new URLSearchParams(search);
  const sheetId = String(sp.get('p') || '').replace(/[^A-Za-z0-9_-]/g, '');
  const tagId = String(sp.get('t') || '').replace(/[^A-Za-z0-9_-]/g, '').toUpperCase();
  let projId = String(sp.get('j') || '').replace(/[^A-Za-z0-9]/g, '').toUpperCase();
  if (!projId && tagId) {
    const m = tagId.match(/^([A-Z0-9]+)-\d+$/);
    if (m) projId = m[1];
  }
  const isDash = sp.get('d') === '1';
  return { sheetId, projId, tagId, isDash };
}

/**
 * Tạo link QR chuẩn duy nhất: ?p=<fileId>&j=<mã dự án>&t=<mã thẻ>
 */
export function buildQrLink(baseUrl, sheetId, projId, tagId) {
  const base = String(baseUrl || '').split('?')[0];
  const qs = [];
  if (sheetId) qs.push('p=' + encodeURIComponent(sheetId));
  let j = String(projId || '').toUpperCase();
  if (!j && tagId) {
    const m = String(tagId).toUpperCase().match(/^([A-Z0-9]+)-\d+$/);
    if (m) j = m[1];
  }
  if (j) qs.push('j=' + encodeURIComponent(j));
  if (tagId) qs.push('t=' + encodeURIComponent(String(tagId).toUpperCase()));
  return qs.length ? `${base}?${qs.join('&')}` : base;
}

/**
 * Đánh giá biểu thức số lượng đơn giản (VD: "475", "25*4+10", "12x6+3", "(25+5)*4").
 * Dùng bộ phân tích toán học thuần (không dùng eval / Function) để tương thích CSP nghiêm ngặt (script-src 'self').
 */
export function evalQtyExpression(s) {
  const cleaned = String(s == null ? '' : s).trim().toLowerCase().replace(/,/g, '').replace(/[x×]/g, '*');
  if (!cleaned) return '';
  if (!/^[0-9+\-*/(). ]+$/.test(cleaned)) return null;

  // Tokenize: số (nguyên/thập phân) và toán tử + - * / ( )
  const tokens = [];
  let i = 0;
  while (i < cleaned.length) {
    const ch = cleaned[i];
    if (ch === ' ') { i++; continue; }
    if ((ch >= '0' && ch <= '9') || ch === '.') {
      let j = i, dot = 0;
      while (j < cleaned.length && ((cleaned[j] >= '0' && cleaned[j] <= '9') || cleaned[j] === '.')) {
        if (cleaned[j] === '.') dot++;
        j++;
      }
      const raw = cleaned.slice(i, j);
      if (dot > 1 || raw === '.') return null;
      const num = Number(raw);
      if (!Number.isFinite(num)) return null;
      tokens.push({ t: 'n', v: num });
      i = j;
      continue;
    }
    if ('+-*/()'.includes(ch)) {
      tokens.push({ t: ch });
      i++;
      continue;
    }
    return null;
  }
  if (!tokens.length) return '';

  let pos = 0;
  const peek = () => tokens[pos] || null;
  const next = () => tokens[pos++] || null;

  function parseExpr() {
    let left = parseTerm();
    if (left === null) return null;
    while (peek() && (peek().t === '+' || peek().t === '-')) {
      const op = next().t;
      const right = parseTerm();
      if (right === null) return null;
      left = op === '+' ? left + right : left - right;
    }
    return left;
  }

  function parseTerm() {
    let left = parseUnary();
    if (left === null) return null;
    while (peek() && (peek().t === '*' || peek().t === '/')) {
      const op = next().t;
      const right = parseUnary();
      if (right === null) return null;
      if (op === '/') {
        if (right === 0) return null;
        left = left / right;
      } else {
        left = left * right;
      }
    }
    return left;
  }

  function parseUnary() {
    if (peek() && (peek().t === '+' || peek().t === '-')) {
      const op = next().t;
      const val = parseUnary();
      if (val === null) return null;
      return op === '-' ? -val : val;
    }
    return parsePrimary();
  }

  function parsePrimary() {
    const tk = peek();
    if (!tk) return null;
    if (tk.t === 'n') { next(); return tk.v; }
    if (tk.t === '(') {
      next();
      const val = parseExpr();
      if (val === null || !peek() || peek().t !== ')') return null;
      next();
      return val;
    }
    return null;
  }

  const v = parseExpr();
  if (v === null || pos !== tokens.length) return null;
  return Number.isFinite(v) && v >= 0 ? Math.round(v * 1000) / 1000 : null;
}

/**
 * Chống Formula Injection khi xuất CSV: thêm tiền tố nháy đơn cho chuỗi bắt đầu bằng = + - @ tab CR.
 */
export function safeCsvCell(v) {
  if (v === null || v === undefined) return '';
  if (typeof v === 'number') return String(v);
  const s = String(v);
  return /^[=+\-@\t\r]/.test(s) ? "'" + s : s;
}

/**
 * Chuẩn hóa đối tượng ô cho SheetJS (XLSX): ép mọi ô chuỗi sang kiểu t:'s', xóa mọi thuộc tính công thức (f).
 */
export function sanitizeXlsxWorksheet(ws) {
  if (!ws) return ws;
  Object.keys(ws).forEach(addr => {
    if (addr.startsWith('!')) return;
    const cell = ws[addr];
    if (!cell) return;
    if (cell.f) delete cell.f;
    if (cell.t !== 'n') {
      cell.t = 's';
      cell.v = String(cell.v ?? '');
    }
  });
  return ws;
}

/**
 * Tách hàng đợi offline theo đúng người dùng và sheetId hiện tại (Mục 3).
 * Không bao giờ tự gửi thẻ của người khác bằng token hiện tại.
 */
export function partitionOfflineQueue(queue, curUser, curSheetId) {
  const list = Array.isArray(queue) ? queue : [];
  const u = String(curUser || '').trim().toLowerCase();
  const sid = String(curSheetId || '').trim();
  const mine = [], others = [], ownerSet = new Set();
  list.forEach((item, idx) => {
    const iu = String(item && item.userName || '').trim();
    const isid = String(item && item.sheetId || '').trim();
    const sameUser = !iu || (u && iu.toLowerCase() === u);
    const sameSheet = !isid || (sid && isid === sid);
    if (sameUser && sameSheet) mine.push({ item, idx });
    else {
      others.push({ item, idx });
      if (iu) ownerSet.add(iu);
    }
  });
  return { mine, others, otherOwners: Array.from(ownerSet) };
}

/**
 * So sánh 2 chuỗi semver (VD: '2.1.2' vs '2.1.1'):
 * - 'same': trùng hoàn toàn
 * - 'patch': cùng major.minor, chỉ khác patch (FE chỉ ghi log, không ép tải lại)
 * - 'major_minor': khác major hoặc minor (cần tải lại để cập nhật)
 */
export function compareMajorMinor(a, b) {
  const pa = String(a || '').trim().split('.').map(x => parseInt(x, 10) || 0);
  const pb = String(b || '').trim().split('.').map(x => parseInt(x, 10) || 0);
  if (pa[0] !== pb[0] || pa[1] !== pb[1]) return 'major_minor';
  if ((pa[2] || 0) !== (pb[2] || 0)) return 'patch';
  return 'same';
}
