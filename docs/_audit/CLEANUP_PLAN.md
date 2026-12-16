# CLEANUP_PLAN — Kiểm kê cấu trúc & Kế hoạch dọn dẹp repo (Giai đoạn 1A)

- **Ngày kiểm kê:** 15/12/2026
- **Nhánh git hiện tại:** `main` (remote: `https://github.com/Hoanbo/the_diem_dem.git`)
- **Cảnh báo quan trọng:** Hiện có **11 file đang sửa (`M`)** và **1 file mới (`?? js/core.js`)** chưa commit trên nhánh `main`. Bước đầu Giai đoạn 2 sẽ tạo nhánh mới `chore/cleanup-and-fe-sync` ngay lập tức để bảo toàn 100% công việc hiện tại.

---

## 1. Kết luận các nghi vấn (1A)

1. **`Code.gs` vs `BE.txt` vs `server/`:**
   - `Code.gs` và `BE.txt` giống hệt nhau 100% (`155.654 bytes`, `sha256=1fd1312c3cee`, `APP_VERSION = '2.0.0'`). → Chọn **`backend/Code.gs`** làm nguồn duy nhất; chuyển `BE.txt` vào `_archive/`.
   - `server/` là bản Node.js thử nghiệm cũ (14/12, chưa có HMAC token, pepper, kỳ kiểm kê, `historyForRole_`), đang bị `.gitignore` chặn. → Đề xuất chuyển vào `_archive/server-prototype/` (hoặc giữ ngoài git) vì BE chính thức là Google Apps Script.
2. **`appsscript.json`:**
   - Hiện có `timeZone: "Asia/Ho_Chi_Minh"`, `runtimeVersion: "V8"`, `webapp: { executeAs: "USER_DEPLOYING", access: "ANYONE_ANONYMOUS" }` — đã đúng, nhưng **chưa có `oauthScopes`** tường minh. Đề xuất bổ sung `oauthScopes` tối thiểu (`spreadsheets`, `drive`, `script.external_request`, `userinfo.email`) khi chuyển vào `backend/appsscript.json`.
3. **`CHANGELOG.md` vs `CHANGES.md`:**
   - Trùng vai trò: `CHANGELOG.md` là lịch sử bản v2→v3 cũ (còn nhiều chữ `v3`, `MỚI`), `CHANGES.md` là danh sách thay đổi bản 2.0.0. → Hợp nhất vào 1 `CHANGELOG.md` sạch ở gốc, lưu bản cũ vào `_archive/`.
4. **7 file `.docx` ở thư mục gốc:**
   - **3 file mới nhất (sạch 0 vi phạm `MỚI`/`v3`/`PIN mẫu`):** `01_Tom_Tat_Cho_Quan_Ly.docx`, `02_Huong_Dan_Van_Hanh.docx`, `03_Phu_Luc_Ky_Thuat_IT.docx` → chuyển vào `docs/`.
   - **4 file lỗi thời (còn 36–49 chữ `MỚI`, `v3`, `1234`/`9999`):** `The_Kiem_Dem_QR_-_Ban_Quan_Ly_v3.docx`, `..._v3.1.docx`, `The_Kiem_Dem_QR_-_Ban_Ky_Thuat_IT_v3.docx`, `..._v3.1.docx` → chuyển vào `docs/_archive/`.
5. **Các script Python & `IMAGES_TODO.md`:**
   - `build_docs_2_0.py` (đang dùng để sinh 3 file docx chuẩn) + `chup_anh.py` (chụp ảnh FE) → chuyển vào `tools/`, sửa đường dẫn dùng `Path(__file__).resolve().parent.parent` thay vì hardcode `c:\Users\MSI\Documents\GitHub\the_diem_dem`.
   - `build_v3_docx.py` (lỗi thời, gắn nhãn `[MỚI]`) → chuyển vào `_archive/`.
   - `IMAGES_TODO.md` → chuyển vào `docs/IMAGES_TODO.md`.
6. **`package-lock.json`:**
   - Không có `package-lock.json` mồ côi ở gốc; chỉ có `server/package-lock.json` đi kèm `server/package.json` (thuộc prototype Node.js).
7. **`.gitignore` hiện thiếu:**
   - `node_modules/`, `.clasp.json`, `*.pyc`, `.env*`, `_tmp/`, `docs/_audit/`.
   - **Cảnh báo bí mật:** `js/store.js:20` hiện đang chứa `DEFAULT_SHEET_ID = "1bSWcEmlgTi0MV56LL_UEeBNK-gqzEjPsynYmvkZc-4Q"` trong repo git công khai! Cần gỡ ID thật khỏi mã nguồn được commit và đưa vào `js/config.js` (chỉ đọc `?p=` từ QR/URL).
8. **Tên thư mục `the_diem_dem`:**
   - Đúng là gõ nhầm của `the_kiem_dem` (cả tên repo remote `Hoanbo/the_diem_dem.git`). Các script Python đang hardcode chuỗi này. Sau khi sửa script dùng đường dẫn tương đối, bạn có thể tự đổi tên repo trên GitHub + thư mục cục bộ mà không hỏng gì (sẽ kèm hướng dẫn 3 lệnh cụ thể).

---

## 2. Bảng kiểm kê từng file & Hành động đề xuất

| File / Thư mục hiện tại | Dung lượng | Vai trò & Bằng chứng | Hành động đề xuất | Đích đến | Rủi ro |
|---|---:|---|---|---|---|
| `index.html`, `index.css`, `manifest.json`, `sw.js` | 37 KB | FE chính (PWA Netlify, `sw.js` precache) | **DI CHUYỂN** (`git mv`) | `web/` | Trung bình — cần `netlify.toml` (`publish = "web"`), giữ nguyên URL gốc nên QR đã in không hỏng |
| `js/` (9 file: `core,config,store,api,ui,app,views/*`) | 81 KB | Mã nguồn FE ES Modules (import từ `index.html`) | **DI CHUYỂN** (`git mv`) | `web/js/` | Thấp — đường dẫn tương đối giữ nguyên |
| `images/` (16 ảnh PNG) | 4.3 MB | Ảnh minh họa cho tài liệu Word (không dùng trong `index.html` hay `sw.js`) | **DI CHUYỂN** | `docs/images/` | Thấp — cập nhật đường dẫn trong `tools/build_docs_2_0.py` & `tools/chup_anh.py` |
| `Code.gs` | 152 KB | Nguồn BE Apps Script chính (`2.0.0`) | **DI CHUYỂN** | `backend/Code.gs` | Thấp (không chạy trên Netlify) |
| `appsscript.json` | 0.2 KB | Manifest Apps Script (chưa track git) | **DI CHUYỂN** | `backend/appsscript.json` | Thấp — bổ sung `oauthScopes` |
| `BE.txt` | 152 KB | Bản copy trùng 100% của `Code.gs` | **LƯU TRỮ** | `_archive/BE.txt` | Không |
| `01_Tom_Tat_Cho_Quan_Ly.docx` | 39.7 KB | Tài liệu Quản lý hiện hành (`2.0.0`) | **DI CHUYỂN** | `docs/` | Không |
| `02_Huong_Dan_Van_Hanh.docx` | 1.23 MB | Tài liệu Vận hành hiện hành (`2.0.0`) | **DI CHUYỂN** | `docs/` | Không |
| `03_Phu_Luc_Ky_Thuat_IT.docx` | 2.31 MB | Tài liệu Kỹ thuật IT hiện hành (`2.0.0`) | **DI CHUYỂN** | `docs/` | Không |
| `The_Kiem_Dem_QR_*_v3*.docx` (4 file) | 20.8 MB | Tài liệu cũ (còn `MỚI`, `v3`, `1234`/`9999`) | **LƯU TRỮ** | `docs/_archive/` | Không |
| `build_docs_2_0.py`, `chup_anh.py` | 64.2 KB | Công cụ sinh tài liệu & chụp ảnh | **DI CHUYỂN** | `tools/` | Thấp — sửa đường dẫn tương đối |
| `build_v3_docx.py` | 46.2 KB | Script dựng tài liệu cũ | **LƯU TRỮ** | `_archive/` | Không |
| `IMAGES_TODO.md` | 1.2 KB | Danh sách ảnh cần chụp bổ sung | **DI CHUYỂN** | `docs/IMAGES_TODO.md` | Không |
| `CHANGELOG.md` + `CHANGES.md` | 19.1 KB | Nhật ký thay đổi (trùng nhau) | **HỢP NHẤT** | `CHANGELOG.md` (bản cũ vào `_archive/`) | Không |
| `TEST_REPORT.md` | 7.1 KB | Báo cáo kiểm thử hiện hành | **GIỮ** | `TEST_REPORT.md` | Không |
| `tests/core.test.mjs` | 7.1 KB | Unit test hàm thuần | **GIỮ + MỞ RỘNG** | `tests/` (+ `contract.test.mjs`) | Không |
| `server/` | ~45 KB (chưa tính `node_modules`) | Prototype Node.js cũ, đã lệch BE 2.0.0 | **LƯU TRỮ** (ngoài git) | `_archive/server-prototype/` | Không |
| `.gitignore` | 0.5 KB | Cấu hình git ignore | **CẬP NHẬT** | `.gitignore` | Không |
| *(Tạo mới)* `README.md`, `netlify.toml` | — | Hướng dẫn tổng & cấu hình deploy/bảo mật Netlify | **TẠO MỚI** | Gốc repo | Thấp — kiểm tra kỹ `publish = "web"` |

---

## 3. Cấu trúc đích đề xuất

```text
the_diem_dem/ (có thể đổi tên thành the_kiem_dem sau khi xong)
├─ web/                       ← FE tĩnh deploy Netlify (index.html, index.css, manifest.json, sw.js, js/)
├─ backend/                   ← Code.gs (nguồn duy nhất), appsscript.json
├─ docs/                      ← 01_Tom_Tat..., 02_Huong_Dan..., 03_Phu_Luc..., IMAGES_TODO.md, images/
│   └─ _archive/              ← 4 bản docx v3/v3.1 cũ
├─ tools/                     ← build_docs_2_0.py, chup_anh.py
├─ tests/                     ← core.test.mjs, contract.test.mjs
├─ _archive/                  ← BE.txt, build_v3_docx.py, CHANGELOG_old.md, server-prototype/
├─ CHANGELOG.md               ← Hợp nhất gọn sạch
├─ TEST_REPORT.md
├─ README.md
├─ netlify.toml               ← publish = "web", CSP & security headers, sw.js no-cache
└─ .gitignore
```

---

## 4. Câu hỏi cần bạn quyết định trước khi chạy Giai đoạn 2

1. **Di chuyển FE vào thư mục `web/` + `netlify.toml` (`publish = "web"`):** Bạn đồng ý chuyển FE vào `web/` (URL Netlify giữ nguyên 100% nên QR đã in không bị ảnh hưởng), hay muốn giữ FE ở thư mục gốc?
2. **`DEFAULT_SHEET_ID` trong `web/js/config.js`:** Vì repo GitHub đang công khai, bạn muốn **xóa ID Sheet thật** khỏi code (web mở bằng link QR `?p=<sheetId>` hoặc lưu ở trình duyệt), hay giữ lại để tiện mở thẳng không cần `?p=`?
3. **Track `backend/Code.gs` trên Git:** Hiện `.gitignore` đang chặn `Code.gs` (theo yêu cầu cũ không đẩy BE lên git). Bạn muốn **giữ chặn `backend/Code.gs` ngoài git** (chỉ lưu cục bộ) hay **đưa `backend/Code.gs` vào git** để quản lý phiên bản?
4. **Tailwind CDN (`index.html:10`):** Hiện `index.css` đã tự viết toàn bộ giao diện, Tailwind CDN không khóa phiên bản và làm chậm tải lần đầu. Bạn có đồng ý **gỡ thẻ `<script src="https://cdn.tailwindcss.com">`** luôn không?

---

## 5. Trạng thái thực hiện (Đã hoàn tất trên nhánh `chore/cleanup-and-fe-sync`)

- **FE giữ ở thư mục gốc** (an toàn tuyệt đối cho PWA scope `/`, `sw.js`, Netlify và QR đã in) + thêm `netlify.toml` (`publish = "."`, Security Headers, `sw.js` no-cache).
- **BE:** `backend/Code.gs` (nguồn duy nhất, `APP_VERSION = '2.0.0'`), `backend/appsscript.json` (đã track git, `timeZone: "Asia/Ho_Chi_Minh"`), `BE.txt` chuyển vào `_archive/BE.txt`.
- **Tài liệu:** 3 bản hiện hành (`01_/02_/03_*.docx`) + `IMAGES_TODO.md` + `images/` chuyển vào `docs/`; 4 bản `*_v3*.docx` cũ chuyển vào `docs/_archive/`.
- **Công cụ & Lưu trữ:** `build_docs_2_0.py`, `chup_anh.py` chuyển vào `tools/` (dùng đường dẫn tương đối); `build_v3_docx.py`, `CHANGELOG_old.md`, `server-prototype/` chuyển vào `_archive/`.
- **Hợp nhất & Mới:** `CHANGELOG.md` hợp nhất gọn sạch, tạo `README.md`, `tests/contract.test.mjs`, cập nhật `.gitignore`. Không có file nào bị xóa vĩnh viễn.

