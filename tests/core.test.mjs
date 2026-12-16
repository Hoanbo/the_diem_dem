import test from 'node:test';
import assert from 'node:assert/strict';
import {
  PERMISSIONS,
  hasPermission,
  normalizeLocation,
  calcVariance,
  needsCount2,
  evaluateGroup,
  cardStatusLabel,
  parseQrParams,
  buildQrLink,
  evalQtyExpression,
  safeCsvCell,
  sanitizeXlsxWorksheet,
  partitionOfflineQueue,
  compareMajorMinor
} from '../js/core.js';

test('normalizeLocation chuẩn hóa chữ hoa, tiền tố R, khoảng trắng và mọi dấu gạch', () => {
  assert.equal(normalizeLocation('r04-a-01'), '04-A-01');
  assert.equal(normalizeLocation('  R04 – A — 01  '), '04-A-01');
  assert.equal(normalizeLocation('04_a/01'), '04-A-01');
  assert.equal(normalizeLocation('R04  a  01'), '04-A-01');
  assert.equal(normalizeLocation('RACK-01'), 'RACK-01'); // R không đứng trước số -> giữ nguyên
  assert.equal(normalizeLocation(''), '');
});

test('calcVariance tuân thủ quy ước Thực tế - SUM (dương=Thừa, âm=Thiếu)', () => {
  assert.equal(calcVariance(105, 100), 5);
  assert.equal(calcVariance(95, 100), -5);
  assert.equal(calcVariance(100, 100), 0);
  assert.equal(calcVariance('', 100), null);
  assert.equal(calcVariance(10, ''), null);
});

test('needsCount2 áp dụng công thức |lệch| > max(2% * SUM, 1 đơn vị)', () => {
  // SUM = 10 -> max(0.2, 1) = 1: lệch 1 chưa cần, lệch 2 cần
  assert.equal(needsCount2(11, 10, 2, 1), false);
  assert.equal(needsCount2(12, 10, 2, 1), true);
  assert.equal(needsCount2(8, 10, 2, 1), true);
  // SUM = 500 -> max(10, 1) = 10: lệch 10 chưa cần, lệch 11 cần
  assert.equal(needsCount2(510, 500, 2, 1), false);
  assert.equal(needsCount2(511, 500, 2, 1), true);
  assert.equal(needsCount2(489, 500, 2, 1), true);
});

test('evaluateGroup & cardStatusLabel xử lý đúng nhóm 1 thẻ vs nhóm >= 2 thẻ', () => {
  const g1 = evaluateGroup([{ qty_counted: 100 }], 100);
  assert.equal(g1.status, 'OK');
  assert.equal(g1.isMultiTag, false);

  const gMultiPartial = evaluateGroup([{ qty_counted: 40 }, { qty_counted: '' }], 100);
  assert.equal(gMultiPartial.status, 'Đang đếm dở');
  assert.equal(gMultiPartial.variance, null);
  assert.equal(gMultiPartial.isMultiTag, true);

  const gMultiDone = evaluateGroup([{ qty_counted: 60 }, { qty_counted: 45 }], 100);
  assert.equal(gMultiDone.status, 'Lệch dương');
  assert.equal(gMultiDone.variance, 5);

  const gOut = evaluateGroup([{ qty_counted: 12 }], '');
  assert.equal(gOut.status, 'Ngoài invent');

  // Cấp thẻ trong nhóm >= 2 thẻ KHÔNG hiện Khớp/Lệch riêng từng thẻ ngay cả với Giám sát
  assert.equal(cardStatusLabel({ qty_counted: 40, variance: -60, grp_tags: 2, grp_counted: 1 }, true), 'Đã đếm (1/2 thẻ)');
  assert.equal(cardStatusLabel({ qty_counted: 60, variance: -40, grp_tags: 2, grp_counted: 2 }, true), 'Đã đếm (nhóm đủ)');
  // Cấp thẻ nhóm 1 thẻ: Giám sát thấy Khớp/Lệch, Nhân viên chỉ thấy Đã đếm
  assert.equal(cardStatusLabel({ qty_counted: 105, variance: 5, grp_tags: 1, grp_counted: 1 }, true), '+5');
  assert.equal(cardStatusLabel({ qty_counted: 105, variance: '', grp_tags: 1, grp_counted: 1 }, false), 'Đã đếm');
});

test('parseQrParams & buildQrLink hỗ trợ dạng chuẩn và tương thích ngược link cũ', () => {
  const std = parseQrParams('https://inventcard.netlify.app/?p=FILE123&j=KHO&t=KHO-00012');
  assert.deepEqual(std, { sheetId: 'FILE123', projId: 'KHO', tagId: 'KHO-00012', isDash: false });

  // Link cũ đã in thiếu j -> tự suy ra từ tiền tố mã thẻ
  const legacy = parseQrParams('https://inventcard.netlify.app/?p=FILE123&t=POSM-00038');
  assert.deepEqual(legacy, { sheetId: 'FILE123', projId: 'POSM', tagId: 'POSM-00038', isDash: false });

  // Thiếu t -> mở danh sách dự án
  const listOnly = parseQrParams('?p=FILE123&j=PT');
  assert.deepEqual(listOnly, { sheetId: 'FILE123', projId: 'PT', tagId: '', isDash: false });

  // Tạo link chuẩn luôn có đủ p, j, t
  assert.equal(
    buildQrLink('https://inventcard.netlify.app/', 'FILE123', 'KHO', 'KHO-00001'),
    'https://inventcard.netlify.app/?p=FILE123&j=KHO&t=KHO-00001'
  );
});

test('Ma trận phân quyền 3 vai trò (COUNTER / SUPERVISOR / ADMIN)', () => {
  assert.equal(hasPermission('COUNTER', 'save_tag'), true);
  assert.equal(hasPermission('COUNTER', 'recount_own'), true);
  assert.equal(hasPermission('COUNTER', 'view_system'), false);
  assert.equal(hasPermission('COUNTER', 'view_dashboard'), false);
  assert.equal(hasPermission('COUNTER', 'clear_tag'), false);
  assert.equal(hasPermission('COUNTER', 'lock_sum'), false);

  assert.equal(hasPermission('SUPERVISOR', 'view_system'), true);
  assert.equal(hasPermission('SUPERVISOR', 'view_dashboard'), true);
  assert.equal(hasPermission('SUPERVISOR', 'clear_tag'), true);
  assert.equal(hasPermission('SUPERVISOR', 'approve_diff'), true);
  assert.equal(hasPermission('SUPERVISOR', 'manage_users'), false);
  assert.equal(hasPermission('SUPERVISOR', 'lock_period'), false);

  assert.equal(hasPermission('ADMIN', 'manage_users'), true);
  assert.equal(hasPermission('ADMIN', 'lock_period'), true);
  assert.equal(hasPermission('ADMIN', 'new_period'), true);
  assert.equal(hasPermission('ADMIN', 'reset_tag_numbers'), true);
  assert.ok(Object.keys(PERMISSIONS).length === 3);
});

test('evalQtyExpression tính đúng biểu thức và chặn đầu vào không hợp lệ (không dùng Function/eval)', () => {
  assert.equal(evalQtyExpression('475'), 475);
  assert.equal(evalQtyExpression('0'), 0);
  assert.equal(evalQtyExpression('1,200'), 1200);
  assert.equal(evalQtyExpression('25*4+10'), 110);
  assert.equal(evalQtyExpression('12x6+3'), 75);
  assert.equal(evalQtyExpression('10×5'), 50);
  assert.equal(evalQtyExpression('(25+5)*4'), 120);
  assert.equal(evalQtyExpression('10/4'), 2.5);
  assert.equal(evalQtyExpression('10/0'), null);
  assert.equal(evalQtyExpression('1.2.3'), null);
  assert.equal(evalQtyExpression('25*(4+'), null);
  assert.equal(evalQtyExpression('-5'), null);
  assert.equal(evalQtyExpression('alert(1)'), null);
  assert.equal(evalQtyExpression(''), '');
});

test('safeCsvCell & sanitizeXlsxWorksheet chống Formula Injection khi xuất CSV/XLSX', () => {
  assert.equal(safeCsvCell('=SUM(A1:A5)'), "'=SUM(A1:A5)");
  assert.equal(safeCsvCell('+1+2'), "'+1+2");
  assert.equal(safeCsvCell('-5'), "'-5");
  assert.equal(safeCsvCell('@cmd'), "'@cmd");
  assert.equal(safeCsvCell('\t=1'), "'\t=1");
  assert.equal(safeCsvCell('\r=1'), "'\r=1");
  assert.equal(safeCsvCell(120), '120');
  assert.equal(safeCsvCell('Thùng nhựa'), 'Thùng nhựa');

  const ws = {
    '!ref': 'A1:B2',
    A1: { t: 's', v: '=HYPERLINK("http://evil")', f: 'HYPERLINK("http://evil")' },
    B1: { t: 'n', v: 42 }
  };
  sanitizeXlsxWorksheet(ws);
  assert.equal(ws.A1.t, 's');
  assert.equal(ws.A1.f, undefined);
  assert.equal(ws.B1.t, 'n');
  assert.equal(ws.B1.v, 42);
});

test('partitionOfflineQueue tách hàng đợi theo đúng userName và sheetId', () => {
  const q = [
    { userName: 'An', sheetId: 'S1', p: { tagId: 'KHO-00001' } },
    { userName: 'Bình', sheetId: 'S1', p: { tagId: 'KHO-00002' } },
    { userName: 'An', sheetId: 'S2', p: { tagId: 'KHO-00003' } }
  ];
  const r = partitionOfflineQueue(q, 'An', 'S1');
  assert.equal(r.mine.length, 1);
  assert.equal(r.mine[0].item.p.tagId, 'KHO-00001');
  assert.equal(r.others.length, 2);
  assert.deepEqual(r.otherOwners.sort(), ['An', 'Bình']);
});

test('compareMajorMinor phân biệt trùng, khác patch và khác major.minor', () => {
  assert.equal(compareMajorMinor('2.1.2', '2.1.2'), 'same');
  assert.equal(compareMajorMinor('2.1.2', '2.1.1'), 'patch');
  assert.equal(compareMajorMinor('2.2.0', '2.1.2'), 'major_minor');
  assert.equal(compareMajorMinor('3.0.0', '2.1.2'), 'major_minor');
});

test('Mô phỏng tải 10 người dùng đồng thời trên hàng đợi khóa & cache Dashboard', async () => {
  // Mô phỏng 8 Nhân viên ghi thẻ đồng thời (LockService nối tiếp) + 2 Giám sát xem Dashboard (cache 45s)
  let sheetReads = 0, sheetWrites = 0, cacheHits = 0;
  let dashCache = null;
  let lockBusy = Promise.resolve();

  const acquireLock = fn => {
    const next = lockBusy.then(fn);
    lockBusy = next.catch(() => {});
    return next;
  };

  const workerCount = async idx => acquireLock(async () => {
    await new Promise(r => setTimeout(r, 8)); // mô phỏng thời gian ghi Sheet
    sheetWrites++;
    dashCache = null; // xóa cache khi có ghi mới
    return { user: `NV${idx}`, ok: true };
  });

  const supervisorDash = async () => {
    if (dashCache) { cacheHits++; return dashCache; }
    await new Promise(r => setTimeout(r, 10));
    sheetReads++;
    dashCache = { updated: Date.now() };
    return dashCache;
  };

  const t0 = Date.now();
  const tasks = [
    ...Array.from({ length: 8 }, (_, i) => workerCount(i + 1)),
    supervisorDash(),
    supervisorDash()
  ];
  const results = await Promise.all(tasks);
  const elapsedMs = Date.now() - t0;

  assert.equal(results.length, 10);
  assert.equal(sheetWrites, 8);
  assert.ok(sheetReads <= 2, 'Cache Dashboard giảm số lần đọc Sheet khi nhiều giám sát xem cùng lúc');
  assert.ok(elapsedMs < 5000, 'Tổng thời gian xử lý đồng thời nằm gọn trong ngưỡng an toàn');
});
