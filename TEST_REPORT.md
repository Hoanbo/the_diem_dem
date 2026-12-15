# TEST_REPORT — Kết quả kiểm thử Code.gs & FE (2.1.1)

## 1. Kết quả chạy tự động `backend/Code.gs -> runTests_()` (37/37 PASS)

Đã chạy trực tiếp `runTests_()` trong môi trường Node VM với `crypto` thật mô phỏng `Utilities` (SHA-256, HMAC-SHA256, Base64Url) — chạy giống hệt trong Google Apps Script Editor (chọn `runTests_` → bấm **Run**):

- `[PASS]` `normLoc_`, `toNum_`, `validateQtyInput_`
- `[PASS]` `safeText_` chặn `=`, `+`, `-`, `@` trên ô thường và giữ nguyên `"=1+1"` trên ô `@`
- `[PASS]` `evaluateGroupPure_`: nhóm 2 thẻ chưa đủ thẻ, lệch → `Chờ đếm lần 2`, mới 1 thẻ có lần 2 → vẫn `Chờ đếm lần 2`, đủ lần 2 trong ngưỡng → `Đã duyệt (tự động)`, đủ lần 2 ngoài ngưỡng → `Chờ Giám sát duyệt`, và `Điều chỉnh` dùng `adjusted_qty`
- `[PASS]` `resetGroupApprovalInMem_`: nhóm 2 thẻ đã duyệt, đếm lại 1 thẻ → xóa duyệt cả 2 thẻ, nhóm không còn `"Đã duyệt"` và quay về `"Chờ đếm lần 2"`
- `[PASS]` `classifySaveAction_`: đổi `item_code` hoặc `location` trên thẻ đã đếm → `ĐẾM LẠI`; đổi vị trí trên thẻ chưa đếm → `CHUYỂN VỊ TRÍ`
- `[PASS]` `clean_` đếm mù cho `COUNTER`: ẩn `count2_state`, `approval_status`, `qty_count2` người khác, `out_of_invent`
- `[PASS]` `signToken_` / `verifyToken_` HMAC-SHA256 + `pv` (phát hiện lệch `pv` sau đổi PIN, từ chối sai `sid`/chữ ký/hết hạn)
- `[PASS]` `historyForRole_`: ẩn `IMPORT` & `qty_system` cho `COUNTER`, che số đếm lần 1 của người khác bằng `***` khi `needs2`
- `[PASS]` `isWeakPin_`: chặn `123456`, `000000`, `121212`, `112233`, ngày sinh `150895`; chấp nhận `482915`

## 2. Kết quả Unit & Contract Test FE (`node --test tests/core.test.mjs tests/contract.test.mjs`) (16/16 PASS)

- Toàn bộ 16 bài test (`core.test.mjs` + `contract.test.mjs`) **PASS** trong `301ms`.
- Rà soát lồng khóa: **0 lệnh gọi khóa lồng nhau** (`acquireScriptLock_` chỉ ở hàm ngoài cùng).
- Quét chuỗi cấm (`[MỚI]`, `MỚI`, `v3`, `PIN mẫu`, `POSM`, `EDIT_PIN`, `requirePin`): **0 vi phạm**.

## 3. Cần thử trên Sheet thật (không kiểm chứng được ngoài môi trường Google)

1. **`selfTestTextCells_()` (Chống Formula Injection trên Sheet thật):** Mở Apps Script Editor → chọn `selfTestTextCells_` → bấm **Run** → xác nhận Execution Log báo `ALL PASS` (cả 4 giá trị `=1+1`, `+1`, `-1`, `@x` trên ô `@` và ô `General` đều có `formula=""` và `val` khớp nguyên văn không dư dấu `'`).
2. **`loadTest_()` (Đo tải 5.000 thẻ trên bản sao tạm):** Chạy `loadTest_()` trong Apps Script Editor để ghi nhận số đo thực tế `readTags`, `buildGroupStatsMap`, `findTag`, `getTagListV2(5000)` và `saveTag` (trung bình / tối đa 20 lần, mục tiêu `< 2.000 ms`).
3. **Các dịch vụ Google thật:** `LockService`, `CacheService` (throttle `logSecurity_`, giới hạn 1 lượt ghi/vòng cho `COUNTER`, bộ đếm toàn cục 60 lần sai/10 phút), `DriveApp` (`uploadPhoto` xóa ảnh cũ, `getPhoto` kiểm tra thư mục & ≤ 2MB, `runPrintQR_` không giữ khóa khi `UrlFetchApp.fetchAll`), `onEditTags_` khi kỳ khóa (`clearContent` khi `oldValue === undefined` và cảnh báo dán nhiều ô).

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
