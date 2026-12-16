# Hệ thống Thẻ Kiểm Đếm QR (2.0.0)

Ứng dụng kiểm kê kho bằng mã QR gồm **Frontend PWA tĩnh** (triển khai Netlify) và **Backend Google Apps Script Web App** lưu dữ liệu trực tiếp trên Google Sheet & Google Drive.

## 1. Cấu trúc thư mục

```text
.
├─ index.html, index.css, manifest.json, sw.js   ← Frontend PWA tĩnh (giữ ở gốc để bảo toàn URL & QR đã in)
├─ js/                                           ← ES Modules (core, store, api, ui, app, views/, vendor/)
│   ├─ config.example.js                         ← Mẫu cấu hình (sao chép thành js/config.js, không commit bí mật)
│   └─ vendor/                                   ← Thư viện self-host (xlsx@0.18.5, html5-qrcode@2.3.8)
├─ backend/
│   ├─ Code.gs                                   ← Nguồn Backend Apps Script duy nhất (không đẩy lên git công khai)
│   └─ appsscript.json                           ← Manifest Apps Script (timeZone Asia/Ho_Chi_Minh)
├─ docs/                                         ← 3 tài liệu Word hiện hành + IMAGES_TODO.md + _archive/
├─ tools/                                        ← Script dựng tài liệu và chụp ảnh tự động
├─ tests/                                        ← Unit test & Contract test
├─ _archive/                                     ← Lưu trữ bản cũ (không xóa vĩnh viễn)
├─ netlify.toml                                  ← Cấu hình Netlify + Security Headers + sw.js no-cache
├─ CHANGELOG.md                                  ← Nhật ký thay đổi hợp nhất
├─ TEST_REPORT.md                                ← Báo cáo kiểm thử
└─ .gitignore
```

> **Lý do giữ FE ở thư mục gốc (chưa chuyển vào `web/`):** Giữ nguyên đường dẫn gốc của PWA (`start_url: "./"`, `sw.js` scope `"/"`) và cấu hình Netlify hiện hữu, tránh rủi ro đứt liên kết thẻ QR đã in hoặc lệch cấu hình Publish Directory trên Netlify Dashboard.

## 2. Chạy Frontend cục bộ

1. Sao chép `js/config.example.js` thành `js/config.js` và điền `API_URL` của Web App Apps Script.
2. Chạy máy chủ tĩnh cục bộ:
   ```powershell
   python -m http.server 5505
   ```
3. Mở trình duyệt tại `http://localhost:5505/?p=<ID_GOOGLE_SHEET>`.

## 3. Chạy kiểm thử tự động

Chạy toàn bộ Unit Test + Contract Test bằng một lệnh duy nhất (Node.js >= 20):

```powershell
node --test tests/*.test.mjs
```

## 4. Quy trình triển khai (BE trước → FE sau)

1. **Sao lưu:** Tạo bản sao toàn bộ file Google Sheet vào Google Drive.
2. **Backend (Apps Script):**
   - Dán `backend/Code.gs` và `backend/appsscript.json` vào Google Apps Script.
   - Chọn **Triển khai → Quản lý các bản triển khai → Phiên bản mới → Triển khai**.
   - Tải lại Google Sheet → chạy `Thẻ kiểm đếm 📱 → ⚙️ Bảo trì & Quản trị → 🔐 Đăng ký file vào ALLOWED_SHEETS` → chạy `📦 Chạy Migrate dữ liệu an toàn`.
3. **Frontend (Netlify — tự sinh `js/config.js` qua `tools/gen-config.mjs`):**
   - Trong Netlify Dashboard → **Site configuration → Environment variables**, khai báo biến `API_URL` = URL Web App Apps Script (`/exec`). `netlify.toml` sẽ tự chạy `node tools/gen-config.mjs` để sinh `js/config.js` lúc build (không lưu URL/ID thật trong git).
   - Tăng hằng số `CACHE_VERSION` trong `sw.js` khi có thay đổi giao diện/script để trình duyệt tự xóa cache cũ.
   - `netlify.toml` tự áp dụng header bảo mật (CSP, `Permissions-Policy: camera=(self)`) và `Cache-Control: no-cache` cho `sw.js`.
4. **Kế hoạch quay lui (Rollback):**
   - BE: Chọn lại phiên bản triển khai liền trước trong Apps Script.
   - FE: Publish lại bản deploy ổn định trước đó trên Netlify.
   - Dữ liệu: Khôi phục từ bản sao lưu Google Drive (không xóa `ScriptProperties`).

## 5. Ghi chú đổi tên thư mục / remote (tùy chọn)

Nếu muốn đổi tên `the_diem_dem` thành `the_kiem_dem`:
1. Đổi tên repository trên GitHub Settings (`the_diem_dem` → `the_kiem_dem`).
2. Trên máy cục bộ:
   ```powershell
   cd c:\Users\MSI\Documents\GitHub
   Rename-Item the_diem_dem the_kiem_dem
   git -C the_kiem_dem remote set-url origin https://github.com/Hoanbo/the_kiem_dem.git
   ```
