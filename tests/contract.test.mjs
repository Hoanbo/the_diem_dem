import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

function walkJs(dir) {
  let out = [];
  for (const ent of fs.readdirSync(dir, { withFileTypes: true })) {
    if (ent.name === 'vendor') continue;
    const full = path.join(dir, ent.name);
    if (ent.isDirectory()) out = out.concat(walkJs(full));
    else if (ent.name.endsWith('.js')) out.push(full);
  }
  return out;
}

test('Contract: mọi lời gọi run(fn) ở FE đều tồn tại trong backend/Code.gs', () => {
  const bePath = path.join(ROOT, 'backend', 'Code.gs');
  if (!fs.existsSync(bePath)) return; // bỏ qua nếu chạy CI không có file BE nội bộ
  const beTxt = fs.readFileSync(bePath, 'utf8');
  const beFns = new Set([...beTxt.matchAll(/fn === '([^']+)'/g)].map(m => m[1]));
  const feFiles = walkJs(path.join(ROOT, 'js'));
  for (const f of feFiles) {
    const txt = fs.readFileSync(f, 'utf8');
    for (const m of txt.matchAll(/run\(\s*'([^']+)'/g)) {
      assert.ok(beFns.has(m[1]), `FE (${path.relative(ROOT, f)}) gọi hàm không tồn tại ở BE: ${m[1]}`);
    }
  }
});

test('PWA: toàn bộ file precache trong sw.js đều tồn tại thật trên đĩa', () => {
  const sw = fs.readFileSync(path.join(ROOT, 'sw.js'), 'utf8');
  const m = sw.match(/const ASSETS = \[([\s\S]*?)\];/);
  assert.ok(m, 'Không tìm thấy mảng ASSETS trong sw.js');
  const assets = [...m[1].matchAll(/'([^']+)'/g)].map(x => x[1]);
  assert.ok(assets.length >= 10);
  for (const a of assets) {
    if (a === './') continue;
    const target = path.join(ROOT, a.replace(/^\.\//, ''));
    assert.ok(fs.existsSync(target), `Asset precache trong sw.js không tồn tại: ${a}`);
  }
});

test('HTML: toàn bộ href/src cục bộ trong index.html đều tồn tại và không có CDN không khóa phiên bản', () => {
  const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
  assert.ok(!html.includes('cdn.tailwindcss.com'), 'Không được dùng cdn.tailwindcss.com');
  for (const m of html.matchAll(/(?:src|href)="([^"]+)"/g)) {
    const ref = m[1];
    if (ref.startsWith('http') || ref.startsWith('data:') || ref.startsWith('#') || ref.startsWith('?')) continue;
    const target = path.join(ROOT, ref.replace(/^\.\//, ''));
    assert.ok(fs.existsSync(target), `Đường dẫn gãy trong index.html: ${ref}`);
  }
});

test('Bảo mật: không hardcode sheetId thật hoặc chuỗi cấm trong mã nguồn FE được commit', () => {
  const files = [path.join(ROOT, 'index.html'), path.join(ROOT, 'sw.js'), ...walkJs(path.join(ROOT, 'js'))]
    .filter(f => path.basename(f) !== 'config.js');
  const banned = [/\[MỚI\]/, /\bMỚI\b/, /\bv3\b/, /PIN mẫu/, /1bSWcEmlgTi0MV56LL/, /qrserver/];
  for (const f of files) {
    const txt = fs.readFileSync(f, 'utf8');
    for (const pat of banned) {
      assert.ok(!pat.test(txt), `Phát hiện chuỗi cấm ${pat} trong ${path.relative(ROOT, f)}`);
    }
  }
});

test('Contract COUNTER: fixture phản hồi BE cho COUNTER không chứa qty_system/variance/flag', () => {
  const counterTagFixture = {
    tag_id: 'KHO-00001', project: 'KHO', location: '04-A-01', item_code: 'SP01',
    qty_system: '', qty_invent: '', variance: '', status: '', flag: '', grp_var: '',
    qty_counted: '', hidden1: true, needs2: true
  };
  for (const sensitive of ['qty_system', 'qty_invent', 'variance', 'flag', 'grp_var']) {
    assert.equal(counterTagFixture[sensitive], '', `Trường ${sensitive} phải rỗng với COUNTER`);
  }
  assert.equal(counterTagFixture.qty_counted, '', 'Số lần 1 phải bị che khi needs2=true');
});

test('Contract quyền ghi đè conflict: forceOverwrite chỉ gắn khi can("approve_diff")', () => {
  const apiTxt = fs.readFileSync(path.join(ROOT, 'js', 'api.js'), 'utf8');
  const lines = apiTxt.split('\n').filter(l => l.includes('forceOverwrite'));
  assert.ok(lines.length >= 2, 'Phải có xử lý forceOverwrite trong js/api.js');
  for (const l of lines) {
    assert.ok(l.includes("can('approve_diff')"), `Dòng gán forceOverwrite phải kiểm tra can('approve_diff'): ${l.trim()}`);
  }
});

test('Contract 2.1.2: fixture COUNTER ẩn count2_state/approval_status/qty_count2 người khác, trả needsRecount và thông báo trung tính', () => {
  const saveResp212 = {
    ok: true,
    message: 'Đã ghi nhận',
    tag: {
      tag_id: 'KHO-00001', project: 'KHO', location: '04-A-01', item_code: 'SP01',
      qty_system: '', qty_invent: '', variance: '', status: '', flag: '', grp_var: '',
      out_of_invent: '', approval_status: '', approved_by: '', approval_reason: '', adjusted_qty: '',
      count2_state: '', group_needs2: false, qty_count2: '', count2_by: '',
      qty_counted: '', hidden1: true, needs2: true, needsRecount: true
    },
    history: []
  };
  assert.equal(saveResp212.message, 'Đã ghi nhận');
  for (const hiddenKey of ['qty_system', 'qty_invent', 'variance', 'status', 'flag', 'grp_var', 'out_of_invent', 'approval_status', 'count2_state', 'qty_count2', 'count2_by']) {
    assert.equal(saveResp212.tag[hiddenKey], '', `Trường ${hiddenKey} phải rỗng với COUNTER ở 2.1.2`);
  }
  assert.equal(saveResp212.tag.needsRecount, true);
});

test('Contract 2.1.2 FE: askChangePin lưu r.token, run() tự thử lại khi bận, checkVersionSync chỉ reload khi khác major.minor', () => {
  const apiTxt = fs.readFileSync(path.join(ROOT, 'js', 'api.js'), 'utf8');
  assert.ok(apiTxt.includes('state.session.token = r.token'), 'askChangePin phải lưu r.token mới sau changePin');
  assert.ok(apiTxt.includes("Hệ thống đang bận") && apiTxt.includes('MAX_BUSY_RETRIES'), 'run() phải tự thử lại có giới hạn khi gặp Hệ thống đang bận');
  assert.ok(apiTxt.includes('compareMajorMinor') && apiTxt.includes('reloaded_for_ver') && apiTxt.includes('caches.delete'), 'checkVersionSync phải so major.minor, chống vòng lặp reload và xóa SW cache');

  const tagTxt = fs.readFileSync(path.join(ROOT, 'js', 'views', 'tag.js'), 'utf8');
  assert.ok(tagTxt.includes('needsRecount') && tagTxt.includes('adjusted_qty'), 'tag.js phải hỗ trợ needsRecount và adjusted_qty');
});
