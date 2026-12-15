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
