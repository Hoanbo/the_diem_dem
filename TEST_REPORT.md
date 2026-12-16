# TEST_REPORT — Kết quả kiểm thử Hệ thống Thẻ Kiểm Đếm QR (2.1.2)

## 1. Môi trường Node VM (mô phỏng cục bộ)

### 1.1. `backend/Code.gs -> runTests_()` — **39/39 PASS**
Chạy trong Node VM với `crypto` thật mô phỏng `Utilities` (SHA-256, HMAC-SHA256, Base64Url):
- Chuẩn hóa & kiểm tra đầu vào: `normLoc_`, `toNum_`, `validateQtyInput_`.
- Chống Formula Injection: `safeText_`, `setValuesSafe_` / `setValueSafe_` (tiền tố hóa `=`, `+`, `-`, `@`, `\t`, `\r`, giữ nguyên số, `Date`, `boolean`).
- Máy trạng thái nhóm & Đếm lần 2: `evaluateGroupPure_` (Chưa đủ thẻ → Chờ đếm lần 2 → 1/2 thẻ có lần 2 vẫn Chờ đếm lần 2 → Đã duyệt tự động / Chờ Giám sát duyệt → Điều chỉnh dùng `adjusted_qty`).
- Hủy duyệt toàn nhóm: `resetGroupApprovalInMem_` (đếm lại 1 thẻ trong nhóm đã duyệt → cả nhóm mất duyệt).
- Phân loại `saveTag`: `classifySaveAction_` (đổi mã hàng / vị trí trên thẻ đã đếm → `ĐẾM LẠI`).
- Bảo mật token & PIN: `signToken_` / `verifyToken_` (kèm `pv`, sai `sid`, sai chữ ký, hết hạn), `isWeakPin_` (blocklist + ngày sinh `ddmmyy`).
- Đếm mù: `clean_` cho `COUNTER` (ẩn `count2_state`, `approval_status`, `qty_count2` người khác, `out_of_invent`), `historyForRole_` (ẩn `IMPORT`/`qty_system`, che số đếm người khác bằng `***`).

### 1.2. FE Unit & Contract Test (`node --test tests/core.test.mjs tests/contract.test.mjs`) — **19/19 PASS** (`291ms`)
- Toàn bộ lời gọi `run(fn)` ở FE khớp 100% với `backend/Code.gs`.
- Toàn bộ tài nguyên precache trong `sw.js` và `href`/`src` cục bộ trong `index.html` tồn tại thật, không dùng CDN chưa khóa phiên bản.
- Không có chuỗi cấm (`[MỚI]`, `MỚI`, `v3`, `PIN mẫu`, `POSM`, `sheetId` thật).
- Fixture 2.1.2 xác nhận: phản hồi `COUNTER` ẩn đủ trường nhạy cảm và trả `message: "Đã ghi nhận"`, `needsRecount`; `askChangePin` lưu `r.token`; `run()` tự thử lại có giới hạn khi `"Hệ thống đang bận"`; `checkVersionSync` chỉ tải lại khi khác `major.minor` kèm chống vòng lặp & xóa cache SW.

---

## 2. Môi trường Google thật (dán nguyên văn log)

### 2.1. `runTests()` trên Apps Script Editor — **37/37 PASS** (bản 2.1.1; bản 2.1.2 thêm 2 test `setValuesSafe_` nâng lên 39/39, cần chạy lại sau khi dán 2.1.2)
```text
Thông tin	[PASS] normLoc_ chuẩn hóa R + gạch + khoảng trắng
[PASS] normLoc_ giữ R khi không đứng trước số
[PASS] toNum_ đọc 1,200
[PASS] toNum_ từ chối chữ
[PASS] safeText_ chặn = trên ô thường
[PASS] safeText_ giữ nguyên =1+1 trên ô @ (không dư dấu nháy)
[PASS] safeText_ chặn +
[PASS] safeText_ chặn -
[PASS] safeText_ chặn @
[PASS] safeText_ giữ nguyên chữ thường
[PASS] Nhóm 2 thẻ chưa đếm đủ -> Chưa đủ thẻ, needs2=false
[PASS] Nhóm 2 thẻ tổng 95 vs SUM 100 -> Chờ đếm lần 2
[PASS] Nhóm 2 thẻ mới 1 thẻ có lần 2 -> vẫn Chờ đếm lần 2 (needs2=true)
[PASS] Nhóm 2 thẻ đủ lần 2 tổng 100 -> Đã duyệt (tự động)
[PASS] Nhóm 2 thẻ đủ lần 2 tổng 92 -> Chờ Giám sát duyệt
[PASS] Token HMAC hợp lệ và mang pv
[PASS] pv lệch sau đổi PIN bị phát hiện
[PASS] Token sai spreadsheetId bị từ chối
[PASS] Token sai chữ ký bị từ chối
[PASS] Token hết hạn bị từ chối
[PASS] historyForRole_ ẩn IMPORT/qty_system
[PASS] historyForRole_ che qty_counted của NV_A đối với NV_B khi needs2
[PASS] Chặn PIN yếu 123456
[PASS] Chặn PIN lặp 000000
[PASS] Chặn PIN phổ biến 121212
[PASS] Chặn PIN phổ biến 112233
[PASS] Chặn PIN ngày sinh ddmmyy 150895
[PASS] Chấp nhận PIN mạnh 482915
[PASS] validateQtyInput_ chấp nhận 1,200
[PASS] Hủy duyệt nhóm xóa đủ 2 thẻ
[PASS] Sau khi đếm lại 1 thẻ, nhóm không còn Đã duyệt
[PASS] Sau khi đếm lại 1 thẻ lệch 10, nhóm về Chờ đếm lần 2
[PASS] Đổi mã hàng trên thẻ đã đếm -> ĐẾM LẠI
[PASS] Đổi vị trí trên thẻ đã đếm -> ĐẾM LẠI
[PASS] Đổi vị trí trên thẻ chưa đếm -> CHUYỂN VỊ TRÍ
[PASS] Điều chỉnh dùng adjusted_qty trong báo cáo
[PASS] COUNTER không thấy count2_state, approval_status, qty_count2 người khác
```

### 2.2. `selfTestTextCells()` trên Google Sheet thật — **ALL PASS (8/8)**
```text
Thông tin	ALL PASS
[PASS] Ô "@" với "=1+1": formula="", val="=1+1"
[PASS] Ô thường với "=1+1": formula="", val="=1+1"
[PASS] Ô "@" với "+1": formula="", val="+1"
[PASS] Ô thường với "+1": formula="", val="+1"
[PASS] Ô "@" với "-1": formula="", val="-1"
[PASS] Ô thường với "-1": formula="", val="-1"
[PASS] Ô "@" với "@x": formula="", val="@x"
[PASS] Ô thường với "@x": formula="", val="@x"
```

---

## 3. Danh sách test chưa chạy trên Google thật (Cần thử trên bản sao sau khi dán 2.1.2)

1. **`runTests()` (bản 2.1.2):** xác nhận 39/39 `[PASS]` (gồm `setValuesSafe_` / `setValueSafe_`).
2. **`roundTripInjectionTest()`:** kiểm tra 7 payload nguy hiểm qua toàn bộ chuỗi `saveTag` → `approveDiff` → `importFromPivotCore_` → `buildReconcile` → `buildDashboard` → `runPrintQR_` → `onEditTags_` → `migrateAllCore_` → `openNewPeriodCore_` và `scanFormulas_()` = 0 công thức lạ sau mỗi bước.
3. **`integrationTest()`:** kiểm thử tích hợp end-to-end 3 vai trò (`COUNTER A`, `COUNTER B`, `SUPERVISOR`), đếm mù JSON, hủy duyệt nhóm, chặn ghi lặp, khóa kỳ, `changePin` vô hiệu token cũ.
4. **`loadTest()`:** đo thực tế trên 5.000 thẻ giả: `readTags`, `buildGroupStatsMap`, `getTag`, `getTagListV2(5000)`, `getDashboard`, và `saveTag` 20 lần (**avg**, **p95**, mục tiêu `p95 < 2.000 ms`).
5. **`concurrencyTest()`:** gọi `UrlFetchApp.fetchAll` 10 yêu cầu `saveTag` song song tới Web App bản sao; ghi số liệu thời gian tổng, số thành công và số lần `"Hệ thống đang bận"`.
6. **Thủ công trên Sheet/Web bản sao:** quyền menu (tài khoản không phải ADMIN bị chặn), `onEditTags_` khi kỳ khóa (ô trống → `clearContent`, dán nhiều ô → cảnh báo trong `Kiểm tra hệ thống`), `uploadPhoto`/`getPhoto` (xóa ảnh cũ + kiểm tra thư mục & ≤ 2MB), bộ đếm đăng nhập toàn cục 60 lần sai/10 phút và throttle `logSecurity_`.

---

## 4. Quy trình khôi phục từ bản sao lưu (Disaster Recovery)

Khi cần khôi phục dữ liệu từ file sao lưu trong thư mục Drive **`Kiểm đếm - Sao lưu`**:

1. **Giữ nguyên URL & QR đã in (khuyến nghị ưu tiên):**
   - **Không dùng file sao lưu làm file chính mới** nếu đã in và dán thẻ QR (vì thẻ QR chứa `?p=<sheetId_cũ>&j=<dự_án>&t=<mã_thẻ>`).
   - Thay vào đó, mở file sao lưu và copy dữ liệu các sheet (`Tags *`, `Người dùng`, `Cấu hình`, `Dự án`, `History`) dán đè (Dán chỉ giá trị — `Ctrl+Shift+V`) lại vào **file Google Sheet chính đang gắn với `sheetId` đã in QR**.
   - Chạy lại **Thẻ kiểm đếm 📱 → ⚙️ Bảo trì & Quản trị → 🔧 Sửa lỗi công thức (#ERROR!)** và **📦 Chạy Migrate dữ liệu an toàn** để tái tạo công thức cột `variance`/`status`/`flag` và đồng bộ cột nhóm.
   - **Không xóa `ScriptProperties`** trong Apps Script của file chính để giữ nguyên `PIN_PEPPER` và `TOKEN_HMAC_SECRET`.
2. **Trường hợp bắt buộc chuyển sang `sheetId` mới (file gốc bị xóa/hỏng hoàn toàn):**
   - Mở file sao lưu làm file chính → dán `backend/Code.gs` + `backend/appsscript.json` → chạy **🔐 Đăng ký file vào ALLOWED_SHEETS** để thêm `sheetId` mới.
   - Khôi phục `PIN_PEPPER` từ kho mật khẩu nội bộ vào **Cài đặt dự án → Thuộc tính tập lệnh (`ScriptProperties`)** (nếu mất `PIN_PEPPER`, chạy `Migrate` để sinh pepper mới rồi dùng menu **➕ Thêm / đặt lại PIN người dùng** cấp lại PIN cho mọi tài khoản).
   - **Lưu ý về QR đã in:** mọi thẻ QR cũ mang `?p=<sheetId_cũ>` sẽ không trỏ tới `sheetId` mới; cần cập nhật link/in lại QR mới cho kỳ tiếp theo hoặc cấu hình chuyển hướng `sheetId` nếu dùng chung Web App.
3. **Quay lui phiên bản code Web App (không mất dữ liệu):**
   - Mở **Apps Script → Triển khai → Quản lý các bản triển khai → Chỉnh sửa → chọn lại phiên bản triển khai cũ → Triển khai** (URL Web App không đổi).
