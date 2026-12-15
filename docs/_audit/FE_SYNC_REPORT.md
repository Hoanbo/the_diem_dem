# FE_SYNC_REPORT — Báo cáo đối chiếu đồng bộ FE ↔ BE & Bảo mật (Giai đoạn 1B)

- **Ngày kiểm tra:** 15/12/2026
- **Nguồn BE đối chiếu:** `Code.gs` (`APP_VERSION = '2.0.0'`, đồng nhất `BE.txt`)
- **Nguồn FE đối chiếu:** `index.html`, `index.css`, `sw.js`, `manifest.json`, `js/*.js`, `js/views/*.js`

---

## 1. Bảng đối chiếu chi tiết 14 hạng mục (1B)

| # | Hạng mục | Mức độ | BE kỳ vọng (`Code.gs`) | FE thực tế | Kết luận | Bằng chứng (`file:dòng`) | Cách sửa đề xuất |
|---|---|---|---|---|---|---|---|
| 1 | **Hợp đồng API (`doPost`)** | Cao | 18 hàm: `login`, `changePin`, `getTag`, `getTagList`, `getProjectList`, `getLocations`, `lookupItem`, `codeLocations`, `saveTag`, `saveCount2`, `approveDiff`, `uploadPhoto`, `getPhoto`, `getDashboard`, `getDashboardDiffs`, `reprintTag`, `systemDiag`, `ping`. | FE gọi 14/18 hàm (không gọi hàm nào không tồn tại). 4 hàm BE chưa được FE dùng: `approveDiff`, `reprintTag`, `systemDiag`, `ping`. Xử lý đủ `result`, `error`, `needLogin`, `mustChangePin`, `conflict`, `nochange`. | **Thiếu** (chưa có UI cho `approveDiff`, `reprintTag`) | `Code.gs:1022-1064`; `js/api.js:90-130` | Bổ sung khối UI duyệt chênh lệch (`approveDiff`) & nút in lại thẻ (`reprintTag`) trên `tagView` cho Giám sát/Quản trị; dùng `ping` để đồng bộ `version` & trạng thái kỳ. |
| 2 | **Đăng nhập & Phiên** | Nghiêm trọng | `login(name, pin)` bắt buộc Tên + PIN; `changePin(oldPin, newPin)`; token HMAC lưu ở FE; `needLogin` khi token cũ/hết hạn. | Đã có `#loginName` + `#loginPin` và `#changePinBox` gọi đúng thứ tự `changePin(o, n1)`. Token lưu `localStorage['session']` (không đưa vào URL/SW). **LỖI:** Khi `Đăng xuất` (`btnLogout`) hoặc đổi user, FE **KHÔNG xóa cache `c:*` trong `localStorage`** → nếu Giám sát đăng xuất rồi Nhân viên dùng chung máy offline/SWR có thể thấy cache cũ của Giám sát! | **Lệch / Lỗi bảo mật** | `js/app.js:55-57`; `js/api.js:54-83,121` | Viết hàm `clearUserLocalData()` xóa toàn bộ khóa `c:*` trong `localStorage` và `sessionStorage.order` ngay khi đăng xuất hoặc đổi tài khoản. |
| 3 | **Phân quyền & Đếm mù** | Cao | `login` trả mảng `permissions`; BE ép đếm mù ở `clean_`, `lookupItem`, `codeLocations`, `historyForRole_`. | `js/store.js:50` đã ưu tiên `state.session.permissions`, nhưng `js/core.js:23-59` vẫn giữ ma trận `PERMISSIONS` trùng lặp; `js/views/dash.js:318` vẫn kiểm `isBoss()` & ghi `(SUPERVISOR)` thay vì `can('view_dashboard')`. Hàng đợi offline (`tag.js:244`) lưu toàn bộ `fields` gồm cả khóa `qty_system` (dù rỗng với COUNTER). | **Lệch nhẹ** | `js/store.js:50-54`; `js/core.js:23-59`; `js/views/dash.js:318`; `js/views/tag.js:244` | Xóa trường `qty_system` khỏi payload trước khi lưu hàng đợi offline; dùng `can('view_dashboard')` ở `dash.js`; bỏ ma trận quyền thừa ở FE (chỉ giữ helper `can()` đọc `session.permissions`). |
| 4 | **Đếm lần 2 & Duyệt** | Cao | `saveCount2({ tagId, value, accept, reason })`; `approveDiff({ tagId, status, reason })`; trả `count2_state` (`Chờ đếm lần 2`, `Chờ Giám sát duyệt`, `Đã duyệt`, `Đã duyệt (tự động)`, `Điều chỉnh`). | `tag.js:276` gọi `saveCount2({ tagId, value, accept })` thiếu truyền `reason` khi duyệt; chưa hiển thị badge `count2_state` và chưa có UI gọi `approveDiff`. Lỗi "cùng người đếm lần 1" đã hiển thị qua `say(e.message, 'err')`. | **Thiếu** | `js/views/tag.js:53-75,270-280`; `index.html:125-138` | Thêm hiển thị `count2_state`, hỏi `reason` khi bấm Chấp nhận lần 2, và thêm khối `#approveCard` gọi `approveDiff` cho Giám sát/Quản trị. |
| 5 | **Quy tắc nhóm (Vị trí + Mã)** | Trung bình | BE tính chênh lệch & `needs2` theo nhóm (`evaluateGroupPure_`). | `list.js:38-48` đã dùng `cardStatusLabel` không hiện Khớp/Lệch riêng cho nhóm >= 2 thẻ. `tag.js:28-40` có `updateVariance` tự tính preview cho nhóm 1 thẻ (chỉ với Giám sát) và báo tính theo tổng nhóm khi `grp_tags >= 2`. | **Khớp** (có ghi chú preview) | `js/views/list.js:38-48`; `js/views/tag.js:28-40` | Giữ nguyên hoặc ghi rõ "(tạm tính trước khi lưu)" để không nhầm với kết quả BE. |
| 6 | **Offline & Xung đột** | Trung bình | `saveTag` kiểm tra `version` bắt buộc, trả `conflict` với `clean_(cur)` & `historyForRole_`; chỉ Giám sát có `forceOverwrite: true`. | FE giới hạn 50 thẻ; khi `conflict`, COUNTER không thấy số người kia và không có nút Ghi đè; Giám sát gửi `forceOverwrite: true`. **Thiếu:** khi kỳ đã khóa (`Kỳ kiểm kê đã khóa`), `sync()` dừng và hiện lỗi nhưng nên gợi ý rõ cho người dùng. | **Khớp** | `js/api.js:132-198`; `js/ui.js:122-145`; `js/views/tag.js:230-250` | Lọc bỏ `qty_system` khỏi payload lưu offline; giữ nguyên cơ chế `version` để chống trùng bản ghi. |
| 7 | **Kỳ kiểm kê** | Trung bình | `login` & `getDashboard` trả `period`/`periodCode`, `periodStatus` (`Mở`/`Đã khóa`); BE chặn mọi ghi khi `Đã khóa`. | Footer hiện `Kỳ ... (Mở/Đã khóa)` sau khi login, nhưng `tagView` chưa chủ động khóa nút Lưu & hiện banner cảnh báo khi `periodStatus === 'Đã khóa'`. | **Thiếu** | `js/api.js:17-22`; `js/views/tag.js:39-48` | Hiện banner đỏ `"🔒 Kỳ kiểm kê đã khóa — chỉ xem"` và disable nút Lưu trên `tagView` khi `state.session?.periodStatus === 'Đã khóa'`. |
| 8 | **QR & Điều hướng** | Khớp | Link chuẩn `?p=<fileId>&j=<mã dự án>&t=<mã thẻ>`. | `parseQrParams` xử lý đủ 3 tham số, suy `j` từ tiền tố mã thẻ cho link cũ `?p=&t=`, mở danh sách nếu thiếu `t`. | **Khớp** | `js/core.js:158-183`; `js/app.js:16-22`; `js/ui.js:85-96` | Không cần sửa. |
| 9 | **Ảnh đính kèm** | Khớp | `uploadPhoto` kiểm tra magic bytes JPEG, <= 2MB thực, giữ riêng tư; `getPhoto(tagId)` trả `dataUri` có token. | `tag.js:285` nén tối đa `1280px`, JPEG `0.7`; `ui.js:108-120` gọi `getPhoto(tagId)` có token cho link `drive:*`. | **Khớp** | `js/views/tag.js:280-292`; `js/ui.js:108-122` | Thêm kiểm tra kích thước base64 < 2.6MB phía FE trước khi gửi để báo sớm nếu ảnh quá lớn. |
| 10 | **Dashboard & Xuất Excel** | Nghiêm trọng | `getDashboard(proj, forceRefresh)` trả `outInvent`, `pendingApproval`, `unknownManualEdits`, `dupTagIds`, `fromCache`, `diffsTruncated`, `periodCode`, `periodStatus`; `getDashboardDiffs(proj)`. | FE đã dùng đúng tên trường, nút `Làm mới ngay` truyền `forceRefresh = true`, gọi `getDashboardDiffs` khi `diffsTruncated`. **LỖI NGHIÊM TRỌNG:** `exportExcel` (dòng 30-33, 43-44) **chưa thêm tiền tố an toàn `'` cho ô bắt đầu bằng `= + - @`** (CSV/XLSX Formula Injection)! Ngoài ra chưa hiển thị cảnh báo `dupTagIds` và `pendingApproval`. | **Lệch / Lỗi bảo mật** | `js/views/dash.js:27-51,246-265` | Thêm `safeExcelCell(v)` cho mọi cột chữ trong `exportExcel` (cả XLSX và CSV); hiển thị thêm cảnh báo `pendingApproval` và `dupTagIds` trên Dashboard. |
| 11 | **Bảo mật FE (XSS, CDN, Hardcode)** | Nghiêm trọng | Không tin dữ liệu từ Sheet; không lộ bí mật. | (1) `dash.js:300`: `(${p.code})` chưa `esc()`; `dash.js:176`: `data-go="${tagLink(...)}"` chưa `esc()`; `ui.js:11`: cần kiểm tra `esc()` trong custom select. (2) `js/store.js:12,20`: **hardcode `DEFAULT_API_URL` và `DEFAULT_SHEET_ID` thật (`1bSWcEmlgTi0MV56LL...`) trong repo git công khai!** (3) `index.html:10`: tải `cdn.tailwindcss.com` không khóa version & không SRI; `xlsx@0.18.5` và `html5-qrcode@2.3.8` đã khóa version nhưng chưa có SRI. (4) `console.log`: 0 kết quả. | **Lỗi bảo mật** | `js/store.js:12,20`; `js/views/dash.js:20,176,300`; `index.html:10`; `js/ui.js:11,61` | Tách cấu hình sang `js/config.js` (xóa `DEFAULT_SHEET_ID` thật khỏi git, chỉ nhận từ `?p=` hoặc cấu hình nội bộ); bọc `esc()` mọi chỗ `innerHTML`; thêm SRI cho CDN `xlsx` & `html5-qrcode`; xem xét bỏ Tailwind CDN (do `index.css` đã tự style toàn bộ). |
| 12 | **Service Worker & PWA** | Trung bình | Không cache POST/API; cập nhật cache theo version; manifest khớp icon. | `sw.js`: precache khớp toàn bộ 13 file thật, không cache `POST` (`r.method !== 'GET'`), xóa cache cũ khi `activate`, tên cache `kiemdem-2.0.0`. `manifest.json`: dùng inline SVG data URI (không phụ thuộc file icon rời). **Lưu ý:** Nếu chuyển FE vào `web/`, cần giữ nguyên đường dẫn tương đối `./` và cấu hình `netlify.toml` với `Cache-Control: no-cache` cho `sw.js`. | **Khớp** (cần bổ sung `netlify.toml`) | `sw.js:1-36`; `manifest.json:1-9` | Thêm `netlify.toml` với header bảo mật (CSP, `X-Content-Type-Options`, `Referrer-Policy`) và `Cache-Control: no-cache` cho `sw.js`. |
| 13 | **Phiên bản & Chuỗi cũ** | Trung bình | Phiên bản duy nhất `APP_VERSION = '2.0.0'` ở BE (`ping`/`login`), không còn `MỚI`/`v3`/`PIN mẫu`/`1234`/`9999`. | FE đã sạch `MỚI`/`v3`/`PIN mẫu`/`1234`/`9999`, nhưng `APP_VERSION` đang hardcode ở `js/core.js:7` & `index.html:171` thay vì đọc từ BE. Các file cũ ngoài FE (`The_Kiem_Dem_QR_*_v3*.docx`, `CHANGELOG.md`, `build_v3_docx.py`) vẫn chứa hàng chục chữ `MỚI`, `v3`, `1234`, `9999`. | **Lệch nhẹ** | `js/core.js:7`; `index.html:171`; `The_Kiem_Dem_QR_*_v3*.docx` | Đọc version từ `ping`/`login` BE để hiển thị footer; đưa toàn bộ file cũ vào `_archive/`. |
| 14 | **Kiểm thử (Contract Test)** | Trung bình | Có `Code.gs -> runTests_()` (21 test PASS) và `tests/core.test.mjs` (9 test PASS). | Chưa có **contract test** tự động đối chiếu danh sách `fn` FE gọi vs `Code.gs` xử lý, kiểm tra cấu trúc phản hồi `COUNTER` không chứa `qty_system`, và quét đường dẫn gãy (`index.html`/`sw.js`). | **Thiếu** | `tests/core.test.mjs` | Thêm `tests/contract.test.mjs` chạy chung qua 1 lệnh duy nhất (`node --test tests/*.test.mjs`). |

---

## 2. Tóm tắt các đoạn vá đề xuất (cho Giai đoạn 2 sau khi duyệt)

1. **Xóa cache người dùng khi đăng xuất (`js/store.js` & `js/app.js`):**
```js
export function clearUserCache() {
  Object.keys(localStorage).forEach(k => { if (k.startsWith('c:')) localStorage.removeItem(k); });
  sessionStorage.removeItem('order');
}
```
2. **Chống Formula Injection khi xuất Excel/CSV (`js/views/dash.js`):**
```js
const safeExcelCell = v => {
  const s = String(v ?? '');
  return /^[=+\-@\t\r]/.test(s) ? "'" + s : s;
};
```
3. **Tập trung cấu hình vào `js/config.js` (không lưu `sheetId` thật trong repo công khai):**
```js
export const CONFIG = {
  APP_NAME: 'Hệ thống Thẻ Kiểm Đếm QR',
  API_URL: 'https://script.google.com/macros/s/<DEPLOY_ID>/exec',
  MAX_IMAGE_PX: 1280,
  IMAGE_QUALITY: 0.7,
  DASH_REFRESH_MS: 60000,
  MAX_OFFLINE_QUEUE: 50
};
```

---

## 3. Trạng thái sau Giai đoạn 2 (`chore/cleanup-and-fe-sync`)

### Đã sửa (FE)
- **1a. Cache & Đăng xuất:** Gắn `cacheKey` theo `sheetId + user + role`; xóa toàn bộ `c:*` & `sessionStorage.order` khi đăng xuất, `needLogin` hoặc đổi vai trò; cảnh báo giữ nguyên hàng đợi offline nếu còn thẻ chờ.
- **1b. Xuất Excel/CSV an toàn:** Ép toàn bộ ô chuỗi XLSX sang `t:'s'` và xóa `f` (`sanitizeXlsxWorksheet`); gắn tiền tố `'` cho ô CSV bắt đầu bằng `= + - @ \t \r` (`safeCsvCell`); có unit test.
- **1c. Tách cấu hình:** Tạo `js/config.example.js`, đưa `js/config.js` vào `.gitignore`, xóa hoàn toàn `DEFAULT_SHEET_ID` thật khỏi `js/store.js`; báo lỗi rõ khi thiếu `?p=`.
- **1d. Bảo mật `innerHTML`:** Bọc `esc()` đầy đủ tại `dash.js:177,300`, cập nhật quyền `can('view_dashboard')`.
- **1e. Self-host thư viện & PWA:** Tải cục bộ `xlsx@0.18.5` và `html5-qrcode@2.3.8` vào `js/vendor/`, thêm vào precache `sw.js` (`kiemdem-2.0.1`), gỡ hoàn toàn `cdn.tailwindcss.com`.
- **1f. Kỳ kiểm kê đã khóa:** Hiện banner đỏ và vô hiệu hóa Lưu, Đếm lại, Gỡ thẻ, tải ảnh, đếm lần 2 khi `periodStatus === 'Đã khóa'`; lọc bỏ `qty_system` khỏi hàng đợi offline.
- **1g. UI duyệt & in lại:** Bổ sung `#approveCard` (`approveDiff` với lý do bắt buộc), `saveCount2` duyệt có `reason`, nút `#btnReprint` (`reprintTag`) hiển thị đúng theo `permissions`.
- **Kiểm thử:** `tests/core.test.mjs` + `tests/contract.test.mjs` **14/14 PASS**; kiểm tra FE cục bộ **0 console error**, Service Worker đăng ký thành công (`1`).

### Còn lại
- Chụp bổ sung 5 ảnh mới trong `docs/IMAGES_TODO.md` sau khi triển khai BE `2.0.0`.
- Cập nhật `js/config.js` trên Netlify (hoặc biến môi trường build) với `API_URL` chính thức.

### Chờ BE (chưa thay đổi hợp đồng API trong lượt này)
- Triển khai `backend/Code.gs` (`2.0.0`) lên Google Apps Script (**Triển khai → Phiên bản mới**) và chạy `ALLOWED_SHEETS` + `Migrate dữ liệu an toàn` để kích hoạt đầy đủ: đăng nhập **Tên + PIN**, token ký **HMAC-SHA256**, `historyForRole_` lọc theo vai trò, `getPhoto` riêng tư và `getDashboardDiffs`.
- Sau khi toàn bộ môi trường BE đã trả mảng `permissions` lúc đăng nhập, có thể xóa nhánh fallback `hasPermission` (đã đánh dấu `TODO` tại `js/store.js`).

