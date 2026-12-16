# DOC_GAP — Báo cáo đối chiếu Tài liệu hiện có với Mã nguồn `2.1.2` (Bước 1 — Chỉ đọc)

**Ngày rà soát:** 16/12/2026  
**Nguồn sự thật (Code):** `backend/Code.gs` (`APP_VERSION = '2.1.2'`), `backend/appsscript.json`, `index.html`, `index.css`, `js/*`, `sw.js`, `netlify.toml`, `tools/gen-config.mjs`, `tests/*`, `TEST_REPORT.md`, `CHANGELOG.md`.  
**Tài liệu cũ đã đọc:** `docs/01_Tom_Tat_Cho_Quan_Ly.docx`, `docs/02_Huong_Dan_Van_Hanh.docx`, `docs/03_Phu_Luc_Ky_Thuat_IT.docx`, `docs/IMAGES_TODO.md`, `docs/images/*`.

---

## (a) Chỗ tài liệu cũ SAI hoặc LỖI THỜI so với mã nguồn hiện hành

| # | Tài liệu cũ nói | Mã nguồn `2.1.2` thực tế làm | Bằng chứng mã nguồn |
|---|---|---|---|
| 1 | Phiên bản `2.0.0`, dán mã nguồn từ `BE.txt`. | Phiên bản **`2.1.2`**; nguồn duy nhất là `backend/Code.gs` + `backend/appsscript.json` (`BE.txt` đã lưu trữ vào `_archive/`). | `backend/Code.gs:12`, `backend/appsscript.json` |
| 2 | Đăng nhập chỉ cần nhập **mã PIN** (1 ô). | Bắt buộc nhập **Tên tài khoản + mã PIN** (`login(name, pin)`). | `backend/Code.gs:login`, `index.html:#loginBox`, `js/api.js:askLogin` |
| 3 | Băm PIN bằng **SHA-256 + Salt**; sheet `Người dùng` có **6 cột**; khóa sai theo thiết bị và tài khoản. | Băm bằng **HMAC-SHA256 + `PIN_PEPPER`** (lưu trong `ScriptProperties`), so sánh hằng thời gian, tính băm giả khi tài khoản không tồn tại; sheet `Người dùng` có **7 cột** (thêm cột G `Email (tùy chọn)`); khóa 5 lần sai/10 phút theo tài khoản + giới hạn toàn cục 60 lần sai/10 phút (cửa sổ cố định, không khóa tài khoản hợp lệ). | `backend/Code.gs:hashPinV2_`, `USER_HEADERS`, `login`, `isWeakPin_` |
| 4 | Token phiên lưu trên **`CacheService + Properties`**. | Token **stateless ký HMAC-SHA256** (không lưu `ScriptProperties`), gồm `{name, role, sid, pv, iat, exp}`. Đổi/đặt lại PIN đổi `pv` làm token cũ vô hiệu ngay lập tức; `changePin` cấp lại `token` mới. | `backend/Code.gs:signToken_`, `verifyToken_`, `tokenUser_`, `changePin`, `js/api.js:askChangePin` |
| 5 | Chỉ `login` và `ping` là công khai; chưa đăng nhập không xem được gì. | Chế độ **chỉ xem (read-only, đếm mù tuyệt đối)** khi chưa đăng nhập: `PUBLIC_FNS` mở `login`, `ping`, `getProjectList`, `getTagList`, `getTag`, `codeLocations`, `getLocations`; mọi ô hiển thị `readOnly`, ẩn thanh Lưu/Dashboard/ảnh và ẩn toàn bộ số hệ thống. | `backend/Code.gs:doPost`, `clean_`, `js/views/tag.js:applyMode` |
| 6 | Đếm mù chỉ xóa `qty_system`, `qty_invent`, `variance`, `status`, `flag`, `grp_var`. | Đếm mù tuyệt đối ở BE: ẩn thêm `out_of_invent`, `approval_status`, `approved_by`, `approval_reason`, `adjusted_qty`, `count2_state`, `qty_count2`/`count2_by` của người khác; lọc `History` qua `historyForRole_`; `lookupItem` ẩn `exact`/`locations`/`qty`/`total`; giới hạn **1 lần ghi/thẻ/vòng** cho `COUNTER` (chống dò ngưỡng), phản hồi trung tính `"Đã ghi nhận"`. | `backend/Code.gs:clean_`, `historyForRole_`, `saveTag`, `saveCount2`, `doPost:lookupItem` |
| 7 | Đếm lần 2 mô tả theo từng thẻ lẻ; không nói hủy duyệt nhóm. | **Máy trạng thái cấp NHÓM** (`evaluateGroupPure_`): mọi thẻ trong nhóm phải có `qty_count2`; đủ lần 2 trong ngưỡng → `Đã duyệt (tự động)` (`AUTO_OK`, tính là đạt trong Tỷ lệ khớp); ngoài ngưỡng → `Chờ Giám sát duyệt` → `Đã duyệt` / `Điều chỉnh` (bắt buộc nhập `adjusted_qty`). Sửa `qty_counted`/`item_code`/`location` hoặc `GỠ THẺ` của 1 thẻ sẽ **hủy duyệt & xóa lần 2 của MỌI thẻ cùng nhóm** (`HỦY DUYỆT NHÓM`). | `backend/Code.gs:evaluateGroupPure_`, `resetGroupApprovalInMem_`, `saveTag`, `saveCount2`, `approveDiff` |
| 8 | Ảnh đính kèm lưu Drive bật quyền **`ANYONE_WITH_LINK`**. | **SAI hoàn toàn so với hiện tại:** ảnh lưu **riêng tư** (không bật `ANYONE_WITH_LINK`), `uploadPhoto` kiểm tra quyền `upload_photo`, magic bytes JPEG, ≤ 2MB và xóa ảnh cũ vào thùng rác; `getPhoto` yêu cầu token, kiểm tra file thuộc `CFG.PHOTO_FOLDER` và ≤ 2MB. | `backend/Code.gs:uploadPhoto`, `getPhoto`, `isFileInFolder_`, `js/ui.js:openLightbox` |
| 9 | Thư mục ảnh QR là `Kiểm đếm - Ảnh QR`. | Thư mục riêng cho từng file: **`Kiểm đếm - Ảnh QR - <8 ký tự đầu sheetId>`**, tên file gắn hash link đầy đủ; tải theo lô 20 bằng `UrlFetchApp.fetchAll` (không giữ khóa khi tải). | `backend/Code.gs:qrFolderForSpreadsheet_`, `qrFileName_`, `runPrintQR_` |
| 10 | Menu `Bảo trì & Quản trị` có **9 nút**; mọi người mở Sheet đều thấy đủ menu. | `Bảo trì & Quản trị` có **12 nút** (thêm `🙈 Ẩn & khóa bảo vệ sheet Người dùng`, `🔐 Đăng ký file vào ALLOWED_SHEETS`, `🧹 Dọn ảnh QR mồ côi trên Drive`). Menu `onOpen()` **tự động ẩn/hiện theo vai trò** (`ADMIN` thấy đủ; `SUPERVISOR` thấy 3 nút In QR/In lại/Làm mới báo cáo; `COUNTER`/người lạ bị ẩn hoàn toàn menu khi đã có email ADMIN). | `backend/Code.gs:onOpen`, `currentSheetRole_`, `requireMenuRole_`, `protectUsersSheetMenu` |
| 11 | File 3 đang đặt tên `03_Phu_Luc_Ky_Thuat_IT.docx`; vẫn còn dùng `<URL_WEB>` thay vì `<LINK_WEB>`. | Tên file chuẩn cần xuất là **`03_Phu_Luc_Ky_Thuat.docx`**; dùng thống nhất `<LINK_SHEET>`, `<LINK_WEB>`. | Yêu cầu chuẩn hóa |
| 12 | Ảnh cũ trong `docs/images/` bị lỗi thời và lộ thông tin. | `2-1_sheet-nguoi-dung.png` (lộ bảng 4 cột cũ `1234`/`9999`), `4-1_dang-nhap-pin_mobile.png` (form 1 ô PIN cũ), `6-0_uy-quyen-b1..b4.png` (lộ chữ `POSM` và email cá nhân thật `hoankb05@gmail.com`, `hoankb4@gmail.com`). | `docs/images/*` |

---

## (b) Tính năng CÓ trong mã nguồn `2.1.2` nhưng CHƯA có trong tài liệu cũ

1. **Chống Formula Injection toàn diện:** `safeText_`, `setValuesSafe_`, `setValueSafe_`, `scanFormulas_()` trong Kiểm tra hệ thống (báo PASS/FAIL), `backfillSafeTextUnlocked_()`, `restoreQtySystemFormulasUnlocked_()`, `selfTestTextCells_()` (đã PASS 8/8 trên Sheet thật), `roundTripInjectionTest_()`.
2. **Bảo vệ truy cập Sheet & Nhật ký bảo mật:** `ALLOWED_SHEETS` (`registerAllowedSheetMenu`), sheet `Nhật ký bảo mật` (`logSecurity_` có throttle 1 dòng/sự kiện/tài khoản/phút & 200 dòng/giờ), kiểm tra quyền menu fail-closed theo email `ADMIN` & `emergencyOpenMenuBypass_()` (5 phút có hộp thoại xác nhận).
3. **Quy tắc `count1_by` & đổi mã/vị trí trên thẻ đã đếm:** Đổi `item_code` hoặc `location` trên thẻ đã đếm = `ĐẾM LẠI` (bắt buộc `reason`, chỉ `count1_by` hoặc `recount_any`, không fallback `updated_by`; `migrateAllCore_` backfill `count1_by` từ `History` hoặc `"(không rõ)"`).
4. **Hàng đợi Offline theo người dùng & Auto-logout:** Gắn `userName` + `sheetId` cho từng thẻ chờ đồng bộ (`partitionOfflineQueue`), tự đăng xuất sau 30 phút không thao tác (`IDLE_TIMEOUT_MIN`), tự thử lại tối đa 2 lần khi gặp `"Hệ thống đang bận"`, kiểm tra lệch phiên bản theo `major.minor` (chống vòng lặp tải lại & xóa cache SW).
5. **Báo cáo & Xuất Excel nâng cao:** Cột `adjusted_qty` bắt buộc khi chọn `Điều chỉnh`; tách nhóm `Đã duyệt (tự động)` (`AUTO_OK`) không làm giảm Tỷ lệ khớp; cột `Trạng thái duyệt` (`approvalStatus`) trong Excel/CSV và `Đối soát`; chống Formula Injection khi xuất CSV/XLSX (`safeCsvCell`, `sanitizeXlsxWorksheet`); cảnh báo trùng mã thẻ (`dupTagIds`) và thẻ chờ duyệt (`pendingApproval`) trên Dashboard.
6. **Chống sửa tay khi kỳ khóa nâng cao (`onEditTags_`):** Sửa 1 ô có `oldValue === undefined` → `clearContent()`; dán nhiều ô → ghi cảnh báo `History`, `Nhật ký bảo mật` và hiển thị cảnh báo trong `Kiểm tra hệ thống`.
7. **Đánh dấu `printed_at`:** `migrateAllCore_` đánh dấu thẻ cũ `"(đã in trước 2.1)"` để `resetTagNumberMenu` chặn `YES`.
8. **Hạ tầng triển khai & bảo mật FE:** `netlify.toml` (CSP chặt, `Permissions-Policy: camera=(self)`, `/sw.js` `no-cache`), `tools/gen-config.mjs` (biến môi trường `API_URL`), tự lưu vendor `xlsx@0.20.3` & `html5-qrcode@2.3.8`.
9. **Quy trình Khôi phục từ bản sao lưu (Disaster Recovery):** Cảnh báo bản sao có `sheetId` mới và **không mang theo `ScriptProperties`** (`PIN_PEPPER`, `TOKEN_HMAC_SECRET`, `ALLOWED_SHEETS`), hướng dẫn copy dữ liệu giữ nguyên `sheetId` để không hỏng QR đã in và cách cấp lại PIN nếu mất `PIN_PEPPER`.
10. **Bộ kiểm thử tự động:** `runTests()`, `selfTestTextCells()`, `roundTripInjectionTest()`, `integrationTest()`, `loadTest()`, `concurrencyTest()`, và `node --test tests/*.test.mjs`.

---

## (c) Tính năng tài liệu cũ nhắc nhưng mã nguồn KHÔNG CÒN (hoặc đã đổi cách làm)

1. **Khóa sai PIN theo thiết bị (`DEVICE_` làm khóa duy nhất):** Đã bỏ cơ chế tin `DEVICE_` từ client; thay bằng khóa theo tài khoản + bộ đếm toàn cục cố định 60 lần/10 phút.
2. **Ảnh đính kèm dùng link chia sẻ công khai Google Drive:** Đã bỏ hoàn toàn; thay bằng `drive:<fileId>` riêng tư qua API `getPhoto`.
3. **File nguồn `BE.txt`:** Đã chuyển vào `_archive/BE.txt`; nguồn duy nhất hiện tại là `backend/Code.gs`.

---

## (d) Mâu thuẫn nội bộ & điểm cần dọn dẹp giữa 3 tài liệu cũ

1. **Lặp bảng thuật ngữ:** Cả Tài liệu 01 và Tài liệu 02 đều lặp lại nguyên bảng thuật ngữ 12 dòng. → **Sửa:** Đặt bảng thuật ngữ đầy đủ ở đầu Tài liệu 02 (và bản rút gọn cực ngắn hoặc tham chiếu chéo ở Tài liệu 01 & 03 theo đúng nguyên tắc không lặp).
2. **Tài liệu 02 thiếu Phần C (Quản trị trên Google Sheet)** và thiếu mục phân tách rõ **Thẻ giấy vs Dữ liệu web**, thiếu quy trình đánh số liên tục từ đầu đến cuối; bảng sự cố mới chỉ có 8 dòng (chưa đủ 14+ sự cố yêu cầu và chưa trích nguyên văn câu lỗi thật trong mã).
3. **Tài liệu 01 thiếu:** phần giải thích nguyên tắc đếm khách quan ngắn gọn và 5 điều kiện vận hành bắt buộc; còn dùng từ "mã PIN riêng" chưa nêu rõ "Tên + PIN".
4. **Tài liệu 03 thiếu:** bảng đầy đủ 31 cột `TAG_KEYS` + 16 cột `HIST_HEADERS` + 16 khóa `Cấu hình`, bảng toàn bộ API `doPost` (19 hàm `fn`), quy tắc nghiệp vụ đầy đủ một chỗ duy nhất (máy trạng thái nhóm, `normLoc_`, `adjusted_qty`), CSP Netlify, quy trình Disaster Recovery mất `ScriptProperties`, và mục Kiểm thử + Lịch bảo trì.
5. **Trùng file trong `docs/`:** Hiện đang có thêm `docs/Bao_Cao_Tong_Hop_Nang_Cap_2_1_2.docx` (báo cáo tổng hợp) và `docs/03_Phu_Luc_Ky_Thuat_IT.docx` (cần chuyển bản cũ vào `docs/_archive/` bằng `git mv` khi xuất 3 file mới).

---

## (e) Câu hỏi cần bạn quyết định trước khi chạy Bước 2

1. **Thông tin trang bìa (tùy chọn):** Bạn muốn điền tên thật cho `<TÊN_PHỤ_TRÁCH>` và `<LIÊN_HỆ>` ngay bây giờ hay giữ nguyên chỗ giữ chỗ `<TÊN_PHỤ_TRÁCH>`, `<LIÊN_HỆ>`? *(Mặc định nếu bạn không điền: giữ chỗ giữ chỗ `<TÊN_PHỤ_TRÁCH>`, `<LIÊN_HỆ>`.)*
2. **Thẻ giấy ngoài thực tế vs Web:** Trong quy trình kho của bạn, xác nhận lại: **nguồn dữ liệu chuẩn để chốt sổ là trên Web/Google Sheet; phiếu giấy in QR chỉ dùng để nhận diện pallet và viết tay đối chứng khi cần** — đúng không? *(Nếu chưa xác nhận, tôi sẽ ghi `[Cần xác nhận]` ở mục này theo đúng quy tắc.)*
3. **Chụp ảnh minh họa giao diện Web (`2.1.2`) tự động bằng Playwright:** Vì 4 ảnh OAuth Google Sheet (`6-0_uy-quyen-b1..b4.png`) và ảnh `2-1_sheet-nguoi-dung.png` cũ bị lộ email thật / dữ liệu mẫu `1234`/`9999` / chữ `POSM`, tôi đề xuất:
   - **Tự động chạy Playwright** chụp mới toàn bộ ảnh màn hình Web `2.1.2` (đăng nhập Tên+PIN, đổi PIN, Trang chủ Nhân viên / Giám sát, Danh sách thẻ Dãy-Tầng, Chi tiết thẻ chế độ chỉ xem & chỉnh sửa, Duyệt chênh lệch có `Điều chỉnh`, Dashboard Bento Grid, Hàng đợi Offline) với **dữ liệu mô phỏng sạch** (không lộ tên/ID thật) rồi chèn thẳng vào Tài liệu 02 & 03.
   - Loại bỏ toàn bộ ảnh cũ bị lộ email/`POSM`/`1234` khỏi tài liệu và ghi danh sách ảnh Google Sheet cần chụp thủ công vào `docs/IMAGES_TODO.md`.
   - Bạn đồng ý phương án này chứ?
4. **File `docs/Bao_Cao_Tong_Hop_Nang_Cap_2_1_2.docx` vừa tạo trước đó:** Giữ nguyên trong `docs/` hay chuyển vào `docs/_archive/` cùng các bản docx cũ?
