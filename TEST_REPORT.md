# TEST_REPORT — Kết quả kiểm thử Code.gs & FE (2.1.0)

## 1. Kết quả chạy tự động `backend/Code.gs -> runTests_()` (26/26 PASS)

Đã chạy trực tiếp `runTests_()` trong môi trường Node VM với `crypto` thật mô phỏng `Utilities` (SHA-256, HMAC-SHA256, Base64Url) — chạy giống hệt trong Google Apps Script Editor (chọn `runTests_` → bấm **Run**):

- `[PASS]` `normLoc_` chuẩn hóa `R`, dấu gạch dài/ngắn/gạch dưới, khoảng trắng (`RACK/02` giữ nguyên `R`)
- `[PASS]` `toNum_` đọc `"1,200"` thành `1200` và từ chối chuỗi chứa chữ (`"12abc"`)
- `[PASS]` `safeText_` chặn Formula Injection (`=`, `+`, `-`, `@`) trên ô thường; **giữ nguyên `"=1+1"` trên ô định dạng `@` (không dư dấu nháy)**
- `[PASS]` `evaluateGroupPure_` nhóm 2 thẻ chưa đếm đủ → `Chưa đủ thẻ`, `needs2 = false`
- `[PASS]` `evaluateGroupPure_` nhóm 2 thẻ tổng `95` vs SUM `100` → `Chờ đếm lần 2`, `needs2 = true`
- `[PASS]` `evaluateGroupPure_` nhóm 2 thẻ mới 1 thẻ có lần 2 → **vẫn `Chờ đếm lần 2` (`needs2 = true`)**
- `[PASS]` `evaluateGroupPure_` nhóm 2 thẻ đủ lần 2 tổng `100` → `Đã duyệt (tự động)`
- `[PASS]` `evaluateGroupPure_` nhóm 2 thẻ đủ lần 2 tổng `92` → `Chờ Giám sát duyệt`
- `[PASS]` `signToken_` / `verifyToken_` HMAC-SHA256: hợp lệ và mang trường `pv`; phát hiện lệch `pv` sau đổi PIN; từ chối sai `spreadsheetId`, sai chữ ký, hết hạn
- `[PASS]` `historyForRole_`: ẩn `IMPORT` & `qty_system` cho `COUNTER`, che `qty_counted` của người khác bằng `***` khi `needs2 = true`
- `[PASS]` `isWeakPin_`: chặn `123456`, `000000`, chấp nhận `482915`
- `[PASS]` `validateQtyInput_`: chấp nhận `"1,200"`, chặn chữ/phép tính/số âm

### Phân loại test chạy ngoài vs trong Apps Script
- **Chạy được ngoài Apps Script (Node VM + `crypto` mock):** Toàn bộ 26 assertion thuần trong `runTests_()` (đã chạy PASS 26/26).
- **Chỉ chạy được trong Apps Script Editor (cần dịch vụ Google thật):** `loadTest_()` (tạo bản sao tạm 5.000 thẻ giả để đo thời gian `readTags_`, `buildGroupStatsMap_`, `syncGroupValuesForSheet_` rồi tự xóa), kiểm thử `LockService`, `CacheService`, `DriveApp`, `UrlFetchApp.fetchAll`, `onEditTags_`.

## 2. Kết quả Unit & Contract Test FE (`node --test tests/core.test.mjs tests/contract.test.mjs`) (16/16 PASS)

- Toàn bộ 16 bài test (`core.test.mjs` + `contract.test.mjs`, gồm mô phỏng tải 10 người dùng đồng thời, kiểm tra fixture `COUNTER` không chứa `qty_system`/`variance`/`flag`, kiểm tra `forceOverwrite` chỉ gắn khi `can('approve_diff')`, kiểm tra mọi `run(fn)` tồn tại trong `backend/Code.gs`) đều **PASS** trong `286ms`.
- Quét chuỗi cấm (`[MỚI]`, `MỚI`, `v3`, `PIN mẫu`, `POSM`, `EDIT_PIN`, `requirePin`) trong `backend/Code.gs` và FE: **0 vi phạm**.

## 3. Checklist kiểm thử thủ công sau khi Deploy lên Google Apps Script

1. **Triển khai & Migrate:**
   - Sao lưu file Google Sheet vào Google Drive.
   - Dán `Code.gs` và `appsscript.json` → **Triển khai → Quản lý các bản triển khai → Chọn `Phiên bản mới` → Triển khai**.
   - Tải lại Sheet → chạy `Bảo trì & Quản trị → 🔐 Đăng ký file vào ALLOWED_SHEETS` (nếu dùng chung Web App cho nhiều file).
   - Chạy `Bảo trì & Quản trị → 📦 Chạy Migrate dữ liệu an toàn` → xác nhận tạo `Cấu hình`, băm `Người dùng`, dọn `TOK_*`, thêm cột `Kỳ` cho `History`, đặt định dạng `@` cho cột text.
2. **Đăng nhập 3 vai trò (Tên + PIN):**
   - Thử đăng nhập `COUNTER`, `SUPERVISOR`, `ADMIN` → xác nhận PIN cũ/yếu bị buộc đổi qua `#changePinBox`.
   - Ngừng hoạt động 1 tài khoản trên Sheet → gọi API ngay (sau tối đa 60s cache) → xác nhận bị từ chối và buộc đăng nhập lại.
   - Gọi `getTag` bằng tài khoản `COUNTER` → kiểm tra Network response JSON không có `qty_system`, `variance`, `IMPORT` trong `history`.
3. **Offline conflict & Đếm mù:**
   - Mở cùng 1 thẻ trên 2 máy (NV1 & NV2); NV1 lưu trước, NV2 tắt mạng lưu sau rồi bật mạng đồng bộ → xác nhận NV2 nhận báo xung đột mà **không thấy số của NV1**; chỉ Giám sát được bấm Ghi đè.
4. **Khóa kỳ kiểm kê:**
   - Chạy `Kỳ kiểm kê → 🔒 Khóa kỳ kiểm kê & Sao lưu` → xác nhận có 2 bước xác nhận và tạo bản copy trên Drive.
   - Thử lưu từ web → bị từ chối; thử sửa tay 1 ô trên Sheet → `onEditTags_` tự hoàn tác về `oldValue` và ghi cảnh báo vào `History` + `Nhật ký bảo mật`.
5. **Nhập tồn kho có dòng lỗi & In 200 thẻ:**
   - Đặt 1 dòng sai số lượng ở dự án A, dự án B hợp lệ → chạy `Cập nhật tồn kho` → xác nhận bỏ qua dự án A có báo lỗi theo dòng, dự án B vẫn nhập thành công.
   - In 200 thẻ ở chế độ `drive_cache` → kiểm tra thời gian chạy (dưới 4.5 phút) và xác nhận ảnh nằm trong thư mục `Kiểm đếm - Ảnh QR - <sid8>`.

## 4. Các mục chưa kiểm thử tự động được trong môi trường cục bộ

- Thực thi thực tế `SpreadsheetApp`, `DriveApp`, `UrlFetchApp.fetchAll`, `LockService`, `CacheService`, `PropertiesService` và trigger `onEditTags_` trên máy chủ Google.
- Kiểm tra thời gian chạy thực tế in 200 thẻ trên Drive và hiển thị ảnh `=IMAGE("https://drive.google.com/uc?export=view&id=...")` trên trình duyệt.

## 5. Giả định cần duyệt

1. **QR nội bộ (`D1`):** Do Google Sheets `=IMAGE()` không nhận `data:` URI và Apps Script không có sẵn bộ mã hóa PNG chuẩn nhúng gọn, phương án chọn là `qr_mode = drive_cache` (sinh 1 lần qua `UrlFetchApp.fetchAll` theo lô 20 rồi lưu cố định vào thư mục Drive riêng từng file `Kiểm đếm - Ảnh QR - <sid8>` để không gọi dịch vụ ngoài ở các lần mở sau; giữ `external` làm dự phòng). Ảnh QR trên Drive dùng quyền xem theo link để hàm `=IMAGE()` của Google Sheets hiển thị được.
2. **Ảnh chụp bằng chứng (`D4`):** Lưu riêng tư trong Drive của tài khoản triển khai (KHÔNG bật `ANYONE_WITH_LINK`), chỉ người dùng đã đăng nhập có token hợp lệ mới xem được qua endpoint `getPhoto(tagId)` (trả `data:image/jpeg;base64,...`).
3. **Trạng thái người dùng cache 60 giây (`A2`):** Khi Quản trị đổi vai trò hoặc ngừng tài khoản trên Sheet, thay đổi có hiệu lực ngay nếu thao tác qua menu (xóa cache) hoặc tối đa sau 60 giây nếu sửa tay trực tiếp ô trong sheet `Người dùng`.
4. **Cột nhóm trong Sheet (`B1`):** Chọn phương án ghi giá trị cột nhóm (`grp_tags`, `grp_counted`, `grp_var`) trực tiếp từ code theo `normLoc_` thay vì công thức `COUNTIFS`/`SUMIFS` — nhẹ hơn cho Sheet hàng nghìn dòng, không lệch chữ hoa/tiền tố `R` và không bị lỗi dấu ngăn `,`/`;`.

## 6. Rủi ro còn lại

1. **Người có quyền Editor trên file Google Sheet:** Theo kiến trúc Google Sheets, tài khoản có quyền Chỉnh sửa file vẫn có thể mở Sheet trực tiếp (và nếu là Gmail cá nhân ngoài Workspace, `Session.getActiveUser().getEmail()` có thể rỗng nên `requireMenuRole_` không chặn được). **Khuyến nghị bắt buộc:** chỉ chia sẻ file Google Sheet cho **Quản trị**; Nhân viên và Giám sát thao tác qua Web App.
2. **Mất `PIN_PEPPER` hoặc `TOKEN_HMAC_SECRET` trong `ScriptProperties`:** Nếu ai đó xóa toàn bộ Script Properties, toàn bộ token hiện hành sẽ hết hiệu lực (cần đăng nhập lại) và toàn bộ PIN đã băm sẽ không khớp (phải cấp lại PIN qua `addUserMenu`). Không bao giờ xóa `ScriptProperties` trên môi trường đang chạy.
3. **Thay đổi bản chất đăng nhập trên FE:** Sau khi triển khai `Code.gs` bản này, mọi phiên cũ (token UUID) sẽ bị từ chối rõ ràng và người dùng cần đăng nhập lại bằng **Tên tài khoản + PIN** (và đổi PIN >= 6 số nếu đang dùng PIN cũ).
