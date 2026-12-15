# CHANGELOG — Hệ thống Thẻ Kiểm Đếm QR

## Phiên bản 2.1.2 — Chống Injection khi ghi lại, Integration/Load/Concurrency Test & Đồng bộ FE

### 1. Backend (`backend/Code.gs` → `2.1.2`)
- **Chống injection khi ghi lại dữ liệu đã đọc:** Thêm `setValuesSafe_(range, matrix)` và `setValueSafe_(range, val)` (mọi chuỗi đi qua `safeText_`, giữ nguyên số/ngày/boolean). Áp dụng cho `saveTag`, `importFromPivotCore_`, `buildReconcile`, `buildDashboard`, `runPrintQR_` (`=IMAGE(...)` ghi riêng bằng `setFormula`), `onEditTags_`, `migrateLegacyTags_`, `migrateUsersSheet_Unlocked_`, `setConfig_`, `logSecurity_`, `appendHistory_`.
- **Quét công thức lạ & backfill:** Thêm `scanFormulas_()` (chỉ cho phép cột `variance`/`status`/`flag` trên `Tags *` và `=IMAGE(...)` trên `In_QR`), gắn vào `Kiểm tra hệ thống` (báo `FAIL` nếu có công thức lạ). `migrateAllCore_` thêm `backfillSafeTextUnlocked_()` tự tiền tố hóa ô văn bản bắt đầu bằng `= + - @ \t \r` trên các sheet hiện có.
- **Bộ kiểm thử trên Sheet thật (bản sao):**
  - `roundTripInjectionTest()` (`roundTripInjectionTest_`): lưu 7 payload nguy hiểm qua `saveTag`/`approveDiff`, chạy lần lượt `importFromPivotCore_`, `buildReconcile`, `buildDashboard`, `runPrintQR_`, `onEditTags_` giả lập, `migrateAllCore_`, `openNewPeriodCore_`, gọi `scanFormulas_()` sau mỗi bước (assert 0 công thức lạ).
  - `integrationTest()` (`integrationTest_`): kịch bản đầy đủ `COUNTER A`, `COUNTER B`, `SUPERVISOR` (nhóm 3 thẻ lệch → đếm mù → đếm lần 2 → duyệt → đếm lại 1 thẻ hủy duyệt cả nhóm → chặn ghi lặp → đổi vị trí cần lý do → khóa kỳ → đổi PIN vô hiệu token cũ).
  - `loadTest()` (`loadTest_`): 5.000 thẻ giả, đo `readTags`, `buildGroupStatsMap`, `getTag`, `getTagListV2_`, `getDashboard`, và `saveTag` 20 lần (**avg**, **p95**, **max**).
  - `concurrencyTest()` (`concurrencyTest_`): gọi `UrlFetchApp.fetchAll` 10 yêu cầu `saveTag` song song tới Web App bản sao, báo thời gian tổng và số lần `"Hệ thống đang bận"`.

### 2. Frontend (`2.1.2`)
- `js/api.js`: `askChangePin` lưu `r.token` & `r.permissions` mới; `run()` tự thử lại tối đa 2 lần có backoff khi gặp `"Hệ thống đang bận"`; `checkVersionSync` chỉ tải lại khi khác `major.minor` (khác `patch` chỉ `console.info`), chống vòng lặp tải lại (tối đa 1 lần/phiên qua `sessionStorage`) và xóa cache SW trước khi `location.reload()`.
- `js/views/tag.js` & `index.html`: hiển thị thông báo trung tính `r.message`, hỗ trợ `needsRecount` & `count2_state`, xử lý `lookupItem` khi không có `exact`/`locations`, nhắc nhập `reason` bắt buộc khi sửa `qty_counted`/`item_code`/`location` trên thẻ đã đếm, và nhập `adjusted_qty` bắt buộc khi chọn `"Điều chỉnh"`.
- `js/views/dash.js`: thêm cột `Trạng thái duyệt` (`approvalStatus`) khi xuất Excel/CSV và tính `groups.AUTO_OK` vào tỷ lệ khớp.
- `sw.js` (`kiemdem-2.1.2`), `js/config.example.js` (`2.1.2`), `tests/core.test.mjs` + `tests/contract.test.mjs` (19/19 PASS).

### 3. Bảng xác nhận các mục 2.1.1 (1–15)

| Mục 2.1.1 | Trạng thái | Hàm liên quan | Kiểm thử |
|---|---|---|---|
| **1. Không lồng khóa** | **Đã làm** | `ensureSecrets_Unlocked_`, `migrateUsersSheet_Unlocked_`, `migrateAllCore_` | Rà toàn file: 0 lồng khóa |
| **2. Hủy duyệt toàn nhóm** | **Đã làm** | `resetGroupApprovalInMem_`, `saveTag` | `runTests_` (PASS) + `integrationTest_` (chờ chạy trên Sheet) |
| **3. `count1_by` & backfill** | **Đã làm** | `saveTag`, `saveCount2`, `migrateAllCore_` | `integrationTest_` + chạy `migrateAllMenu` trên bản sao |
| **4. Đếm mù tuyệt đối & 1 lần ghi/vòng** | **Đã làm** | `clean_`, `getTagListV2_`, `saveTag`, `saveCount2` | `runTests_` (PASS) + `contract.test.mjs` (PASS) + `integrationTest_` (chờ chạy trên Sheet) |
| **5. Đổi mã/vị trí thẻ đã đếm = ĐẾM LẠI** | **Đã làm** | `classifySaveAction_`, `saveTag` | `runTests_` (PASS) + `integrationTest_` (chờ chạy trên Sheet) |
| **6. Hiệu năng & tải 5.000 thẻ** | **Đã làm (code) / Chờ đo thật** | `syncGroupValuesFromMem_`, `saveTag`, `runPrintQR_`, `loadTest_` | Cần chạy `loadTest()` trên Apps Script để lấy số đo p95 |
| **7. Chống Formula Injection** | **Đã làm** | `safeText_`, `setValuesSafe_`, `setValueSafe_`, `selfTestTextCells_`, `scanFormulas_` | `selfTestTextCells()` trên Sheet thật **ALL PASS 8/8**; cần chạy thêm `roundTripInjectionTest()` |
| **8. Đăng nhập (toàn cục 60/10p, hash giả, throttle log, PIN blocklist, tên Admin)** | **Đã làm** | `login`, `logSecurity_`, `isWeakPin_`, `promptCreateFirstAdmin_` | `isWeakPin_` trong `runTests_` (PASS); bộ đếm CacheService & throttle cần thử trên Sheet thật |
| **9. Quyền menu & `emergencyOpenMenuBypass_`** | **Đã làm** | `requireMenuRole_`, `emergencyOpenMenuBypass_`, các hàm menu | Cần thử bấm menu bằng tài khoản non-ADMIN trên Sheet thật |
| **10. `onEditTags_` kỳ khóa (`clearContent`, dán nhiều ô)** | **Đã làm** | `onEditTags_`, `systemCheckMenu` | Cần thử sửa 1 ô trống & dán nhiều ô khi kỳ khóa trên Sheet thật |
| **11. `printed_at` backfill & chặn YES** | **Đã làm** | `migrateAllCore_`, `resetTagNumberMenu` | Cần thử `migrateAllMenu` + `resetTagNumberMenu` trên bản sao |
| **12. `getPhoto` (thư mục + ≤2MB) & `uploadPhoto` (quyền + xóa ảnh cũ)** | **Đã làm** | `getPhoto`, `uploadPhoto`, `isFileInFolder_` | Cần thử tải 2 ảnh liên tiếp trên Web App bản sao |
| **13. `isPeriodLocked_` dùng `norm_`** | **Đã làm** | `isPeriodLocked_` | `integrationTest_` (chờ chạy trên Sheet) |
| **14. Báo cáo (`approvalStatus`, `AUTO_OK`, `adjusted_qty`)** | **Đã làm** | `evaluateGroupPure_`, `approveDiff`, `computeGroups_`, `getDashboard`, `getDashboardDiffs`, `buildReconcile`, `buildDashboard` | `runTests_` (PASS) + FE `dash.js`/`tag.js` đã đồng bộ |
| **15. Dọn dẹp (comment, hàm thừa, `PERMISSIONS`)** | **Đã làm** | `Code.gs` | Xóa `clearCount2_`, `markTagsPrinted_`; 0 tiền tố A1..E1; kiểm tra `save_tag`/`upload_photo`/`count2_other` |

---

## Phiên bản 2.1.1 — Hardening Backend `backend/Code.gs` (Mục 1–15)

| Mục | Nội dung đã sửa | Hàm / Thành phần ảnh hưởng |
|---|---|---|
| **1. Không lồng khóa** | Tách `ensureSecrets_Unlocked_()` và `migrateUsersSheet_Unlocked_()`; chỉ hàm ngoài cùng (`migrateAllMenu`, `ensureSecrets_`, `migrateUsersSheet_`) giữ `acquireScriptLock_`. Rà toàn file: 0 lệnh lồng khóa. | `ensureSecrets_Unlocked_`, `migrateUsersSheet_Unlocked_`, `migrateAllMenu` |
| **2. Hủy duyệt toàn nhóm** | Khi đổi `qty_counted`/`item_code`/`location` hoặc `GỠ THẺ` của 1 thẻ thuộc nhóm có duyệt/đếm lần 2 → xóa `approval_status`, `approved_by`, `approval_reason`, `qty_count2`, `count2_by`, `adjusted_qty` của **mọi thẻ cùng nhóm** và ghi History `HỦY DUYỆT NHÓM`. | `resetGroupApprovalInMem_`, `saveTag` |
| **3. `count1_by` chuẩn xác** | `ĐẾM LẠI` vẫn còn số đếm → đặt `count1_by = ME_.name` (không xóa). Bỏ fallback `updated_by`. `migrateAllMenu` backfill `count1_by` từ dòng `qty_counted` đầu tiên trong `History`, nếu không có đặt `"(không rõ)"` (chỉ Giám sát được đếm lại). | `saveTag`, `saveCount2`, `migrateAllMenu` |
| **4. Đếm mù tuyệt đối** | Với vai trò không có `view_system`: (a) không trả `count2_state`/`approval_status`, chỉ trả `needsRecount` khi đúng người được yêu cầu đếm lại; (b) giới hạn 1 lần ghi/vòng cho `COUNTER` (chống dò ngưỡng, ghi `COUNTER_REPEAT_WRITE`); (c) ẩn `qty_count2`/`count2_by` của người khác; (d) trả thông báo trung tính `"Đã ghi nhận"` và không lộ trạng thái nhóm khi lỗi. | `clean_`, `getTagListV2_`, `saveTag`, `saveCount2` |
| **5. Đổi mã / vị trí trên thẻ đã đếm** | Trong `saveTag`, đổi `item_code` hoặc `location` trên thẻ đã có `qty_counted` đều phân loại là `ĐẾM LẠI` (bắt buộc `reason`, chỉ `count1_by` hoặc quyền `recount_any`). | `classifySaveAction_`, `saveTag` |
| **6. Hiệu năng & tải 5.000 thẻ** | Đọc thẻ dự án 1 lần/request, cập nhật trong bộ nhớ, đồng bộ chỉ các dòng nhóm khác rỗng bị ảnh hưởng (`syncGroupValuesFromMem_`); bỏ `clearDashCache_()` khỏi `saveTag`/`saveCount2`/`approveDiff`/`onEditTags_`; `runPrintQR_` chỉ giữ khóa quanh tạo thẻ & ghi Sheet (không giữ khi `UrlFetch`/`Drive`); `loadTest_` đo thêm `saveTag` x20 và `getTagListV2_` 5.000 thẻ. | `syncGroupValuesFromMem_`, `saveTag`, `saveCount2`, `approveDiff`, `runPrintQR_`, `loadTest_` |
| **7. Chống Formula Injection** | Thêm `selfTestTextCells_()` thử thực tế `"=1+1"`, `"+1"`, `"-1"`, `"@x"` trên ô `@` và ô thường qua `setValues`; `appendHistory_` đặt `@` cho cột chuỗi và `histRow_` không ghi dấu `'` dư. | `selfTestTextCells_`, `histRow_`, `appendHistory_` |
| **8. Đăng nhập & PIN** | Bộ đếm toàn cục 60 lần sai/10 phút (không giữ `LockService`) chặn tài khoản không tồn tại hoặc đang có lượt sai nhưng không khóa tài khoản hợp lệ; throttle `logSecurity_` (1 dòng/sự kiện/tài khoản/phút, tối đa 200 dòng/giờ); tính băm giả khi tài khoản không tồn tại; mở rộng blocklist PIN + ngày sinh `ddmmyy`; cho nhập tên Admin đầu tiên. | `login`, `logSecurity_`, `isWeakPin_`, `promptCreateFirstAdmin_` |
| **9. Quyền menu & lưu ý Sheet** | `importFromPivot`, `fixFormulaMenu`, `installEditTriggerMenu` yêu cầu `ADMIN`; `printQRMenu`, `printQRQuickMenu`, `printQRFromDialog`, `reprintTagMenu` yêu cầu `SUPERVISOR`. Đổi `emergencyResetAdminEmail_` → `emergencyOpenMenuBypass_` (xác nhận hộp thoại + nhật ký + 5 phút). **Lưu ý bảo mật:** *Quyền chỉnh sửa file Google Sheet tương đương toàn quyền; chỉ chia sẻ quyền chỉnh sửa Sheet cho Quản trị viên.* | `requireMenuRole_`, `emergencyOpenMenuBypass_`, các hàm menu |
| **10. `onEditTags_` kỳ khóa** | Nếu sửa 1 ô mà `oldValue === undefined` → `clearContent()`. Nếu dán nhiều ô khi kỳ khóa → ghi cảnh báo `History` + `Nhật ký bảo mật` + hiển thị cảnh báo trong `Kiểm tra hệ thống`. | `onEditTags_`, `systemCheckMenu` |
| **11. `printed_at`** | `migrateAllMenu` đánh dấu mọi thẻ hiện có chưa có `printed_at` thành `"(đã in trước 2.1)"`; `resetTagNumberMenu` chặn `YES` nếu có thẻ đã in. | `migrateAllMenu`, `resetTagNumberMenu` |
| **12. Bảo mật ảnh** | `getPhoto` kiểm tra file nằm trong `CFG.PHOTO_FOLDER` và kích thước ≤ 2MB; `uploadPhoto` kiểm tra `can_('upload_photo')` và chuyển ảnh cũ của thẻ vào thùng rác (`setTrashed(true)`) sau khi ghi tham chiếu mới. | `getPhoto`, `uploadPhoto`, `isFileInFolder_` |
| **13. `isPeriodLocked_`** | Chuẩn hóa so sánh bằng `norm_(getConfig_().period_status) === 'da khoa'`. | `isPeriodLocked_` |
| **14. Báo cáo & `adjusted_qty`** | Thêm cột `adjusted_qty` (bắt buộc nhập khi chọn `Điều chỉnh`, dùng trong tính chênh lệch & báo cáo); thêm `approvalStatus` vào `diffs`, `getDashboardDiffs`, `Đối soát`; tách `Đã duyệt (tự động)` (`AUTO_OK`) không làm giảm `Tỷ lệ khớp`. | `evaluateGroupPure_`, `approveDiff`, `computeGroups_`, `getDashboard`, `getDashboardDiffs`, `buildReconcile`, `buildDashboard` |
| **15. Dọn dẹp** | Cập nhật comment đầu file (`2.1.1`), xóa hàm không dùng (`clearCount2_`, `markTagsPrinted_`), gỡ tiền tố `A1..E1` trong comment, kiểm tra thực tế `save_tag`, `upload_photo`, `count2_other` trong BE. | `Code.gs` |

### Yêu cầu FE (tương thích 2.1.1)

| Mức độ | File FE | Thay đổi cần đồng bộ |
|---|---|---|
| **Cao** | `js/api.js` (`askChangePin`) | Lưu `r.token` trả về từ `changePin()` vào `state.session.token` (token cũ vô hiệu ngay sau đổi PIN). |
| **Cao** | `js/views/tag.js` (`save`) | Nhắc nhập `reason` khi sửa `qty_counted`, `item_code` hoặc `location` của thẻ đã đếm; hiện `res.message` (`"Đã ghi nhận"`) cho COUNTER. |
| **Cao** | `js/views/tag.js` (`approveDiff`) | Khi chọn trạng thái `"Điều chỉnh"`, hiển thị ô nhập số lượng điều chỉnh bắt buộc và gửi `adjusted_qty`. |
| **Trung bình** | `js/views/dash.js` | Hiển thị thêm cột `Trạng thái duyệt` (`approvalStatus`) khi xuất Excel và hiển thị chỉ số `groups.AUTO_OK` (đã duyệt tự động trong ngưỡng). |
| **Trung bình** | `js/views/tag.js`, `js/views/list.js` | Dùng cờ `tag.needsRecount` (bên cạnh `needs2`) cho vai trò COUNTER. |

---

## Phiên bản 2.1.0 — Nâng cấp Backend `backend/Code.gs` (A1–E1)

### Phần A — Bảo mật (A1–A8)

| Mã | Hiện trạng | Cách sửa | Hàm ảnh hưởng |
|---|---|---|---|
| **A1** | `changePin` kiểm tra trùng PIN với tài khoản khác (dễ lộ thông tin PIN người khác) và chưa có giới hạn thử. | Gỡ `isPinDuplicate_` khỏi `changePin` (chỉ còn dùng nội bộ khi cấp PIN ngẫu nhiên trong `addUserMenu` và không báo lý do trùng). Thêm giới hạn thử 5 lần/10 phút theo tài khoản dưới `LockService`. | `changePin`, `addUserMenu` |
| **A2** | Bộ đếm sai PIN theo tài khoản không nguyên tử; bộ đếm toàn cục gia hạn TTL mỗi lần sai và có thể gây DoS khóa tài khoản hợp lệ. | Đọc/ghi bộ đếm sai theo tài khoản bên trong `acquireScriptLock_`. Bộ đếm toàn cục dùng **cửa sổ cố định** (chỉ đặt TTL khi khởi tạo, không gia hạn), ghi `Nhật ký bảo mật` khi vượt ngưỡng và không chặn tài khoản đang đăng nhập hợp lệ. | `login`, `acquireScriptLock_` |
| **A3** | Đổi hoặc đặt lại PIN không vô hiệu hóa token cũ đã cấp. | Thêm trường `pv` (8 ký tự cuối hash PIN hiện tại) vào payload HMAC token; `tokenUser_` kiểm tra khớp `pv` hằng thời gian (`constTimeEq_`). `changePin` cấp lại `token` có `pv` hiện hành. Không thêm `fn = logout` vì token stateless đã bị vô hiệu khi đổi/đặt lại PIN hoặc hết hạn TTL. | `signToken_`, `tokenUser_`, `login`, `changePin` |
| **A4** | `getOrCreatePropSecret_` có thể tạo ngầm secret ngay trong `doPost`. | Tạo `PIN_PEPPER` và `TOKEN_HMAC_SECRET` một lần duy nhất dưới `LockService` trong `ensureSecrets_()` (gọi từ `setup()` / `migrateAllMenu()`). Trong `doPost`, chỉ gọi `getSecretStrict_()` — nếu thiếu thì báo lỗi rõ `"chưa khởi tạo, chạy Migrate"`. | `ensureSecrets_`, `getSecretStrict_`, `setup`, `migrateAllMenu` |
| **A5** | Khi không lấy được email trong `requireMenuRole_`, menu quản trị vẫn mở. | **Fail-closed:** nếu sheet `Người dùng` đã có ít nhất 1 tài khoản `ADMIN` đang hoạt động gắn email, mà `Session.getActiveUser().getEmail()` rỗng hoặc không khớp `ADMIN` → **CHẶN**. Nếu chưa có `ADMIN` nào gắn email, giữ tương thích và cảnh báo rõ trong `systemCheckMenu()`. Thêm hàm khẩn cấp `emergencyResetAdminEmail_(email)` chạy từ Editor có ghi `Nhật ký bảo mật`. | `requireMenuRole_`, `systemCheckMenu`, `emergencyResetAdminEmail_` |
| **A6** | `saveTag` chỉ coi xóa trắng `qty_counted` là `ĐẾM LẠI`, cho phép sửa trực tiếp sang số khác mà không cần lý do/quyền. | Mọi thay đổi `qty_counted` từ đã có số sang giá trị khác (hoặc xóa trắng) đều bị server coi là `ĐẾM LẠI`: bắt buộc `reason`, chỉ `count1_by` (fallback `updated_by`) hoặc vai trò có quyền `recount_any` được phép; còn lại từ chối và ghi `Nhật ký bảo mật`. | `saveTag` |
| **A7** | `approveDiff` chưa chặn thẻ chưa đếm; `reprintTag` chưa giới hạn độ dài lý do; lỗi `waitLock` trả tiếng Anh thô. | `approveDiff` yêu cầu `toNum_(qty_counted) !== null`; `reprintTag` giới hạn lý do 300 ký tự; bọc `LockService.waitLock` qua `acquireScriptLock_()` trả thông báo tiếng Việt thân thiện. | `approveDiff`, `reprintTag`, `acquireScriptLock_` |
| **A8** | `lookupItem`, `getTag`, `getTagListV2_` có thể để lộ `out_of_invent`, `exact`, `locations` cho vai trò không có `view_system`. | Khi `blind_()` (không có `view_system`): `clean_` và `getTagListV2_` ẩn `out_of_invent`; `lookupItem` chỉ trả `{ found, name, others }` (ẩn `exact`, `qty`, `locations`, `total`; trong `others` ẩn `qty`/`counted`). | `clean_`, `getTagListV2_`, `lookupItem` |

### Phần B — Máy trạng thái Đếm lần 2 theo NHÓM (B1–B4)

| Mã | Hiện trạng | Cách sửa | Hàm ảnh hưởng |
|---|---|---|---|
| **B1** | `needs2` và kiểm tra lần 2 còn rời rạc giữa thẻ lẻ và nhóm. | Hợp nhất máy trạng thái cấp nhóm vào hàm thuần `evaluateGroupPure_`: `Chưa kiểm` → `Chưa đủ thẻ` → `Đủ thẻ trong ngưỡng` / `Chờ đếm lần 2` (yêu cầu **mọi thẻ trong nhóm** đều có `qty_count2`) → đủ lần 2 so tổng `(qty_count2 ?? qty_counted)` với SUM nhóm: trong ngưỡng → `Đã duyệt (tự động)`, ngoài ngưỡng → `Chờ Giám sát duyệt` → `Đã duyệt` / `Điều chỉnh`. | `evaluateGroupPure_`, `count2StateOf_` |
| **B2** | `saveCount2` không kiểm tra trạng thái nhóm và chỉ cập nhật từng thẻ riêng lẻ. | `saveCount2` chỉ nhận khi nhóm ở trạng thái `Chờ đếm lần 2` (Giám sát có thể ghi đè kèm lý do); chặn trùng người theo `count1_by`; `accept` chỉ hợp lệ khi `Chờ Giám sát duyệt`; tự động cập nhật đồng loạt các thẻ cùng nhóm khi sang `Đã duyệt (tự động)` hoặc `Đã duyệt`. | `saveCount2` |
| **B3** | Các hàm danh sách, Dashboard và khóa kỳ tính trạng thái lệch nhau. | `clean_`, `getTagListV2_`, `getDashboard`, `lockPeriodMenu` dùng chung `buildGroupStatsMap_` + `evaluateGroupPure_`. Bổ sung unit test nhóm 2 thẻ có 1 thẻ đếm lần 2 → thẻ còn lại vẫn `Chờ đếm lần 2`. | `clean_`, `getTagListV2_`, `getDashboard`, `lockPeriodMenu`, `runTests_` |
| **B4** | Nhóm 1 thẻ trước đây còn phụ thuộc công thức trên Sheet. | `clean_` luôn lấy `variance` và `status` từ `evaluateGroupPure_` cho mọi thẻ (kể cả nhóm 1 thẻ). Công thức trên Sheet chỉ giữ để người dùng quan sát trực tiếp trong Sheet. | `clean_` |

### Phần C — Hiệu năng & Hạn mức (C1–C4)

| Mã | Hiện trạng | Cách sửa | Hàm ảnh hưởng |
|---|---|---|---|
| **C1** | Một request có thể đọc sheet thẻ của dự án nhiều lần. | Thêm bộ nhớ đệm trong phiên thực thi `TAGS_MEM_CACHE_` cho `readTags_(proj)` (xóa cache khi ghi để bảo đảm nhất quán), đảm bảo tối đa 1 lần đọc/dự án/request. | `readTags_`, `invalidateTagsCache_`, `saveTag` |
| **C2** | `syncGroupValuesForSheet_` ghi lại toàn bộ 3 cột nhóm cho mọi dòng trong sheet. | Nhận tập `affectedKeys` và chỉ ghi các đoạn dòng liên tiếp thuộc nhóm bị ảnh hưởng. | `syncGroupValuesForSheet_` |
| **C3** | `getHistory_` đọc từng khối 500 dòng từ cuối lên. | Dùng `TextFinder` trên cột B (`Mã thẻ`), lấy `N` vị trí cuối rồi đọc trực tiếp từng dòng khớp. | `getHistory_` |
| **C4** | Chưa có công cụ đo thời gian và thử tải 5.000 thẻ. | Thêm khóa cấu hình `debug` (`Có`/`Không`) và `perfLog_()` đo ms cho `getTag`, `saveTag`, `getTagListV2_`. Thêm hàm `loadTest_()` tạo bản sao tạm 5.000 thẻ giả để đo tốc độ rồi tự xóa. | `perfLog_`, `getTag`, `saveTag`, `getTagListV2_`, `loadTest_` |

### Phần D & E — Hồi quy, Dọn dẹp & QR (D1–D6, E1)

| Mã | Hiện trạng | Cách sửa | Hàm ảnh hưởng |
|---|---|---|---|
| **D1** | `importFromPivot` bỏ qua danh sách `"Không khớp invent"`. | Khôi phục danh sách `"Không khớp invent"` (tối đa 30 mã kèm tổng số) trong thông báo kết quả. | `importFromPivot` |
| **D2** | `onEditTags_` khi sửa tay `qty_counted` chưa điền lại các cột phụ thuộc và cột nhóm. | Khi sửa tay `qty_counted` (kỳ đang mở), tự điền `last_count_date`, `sum_locked_at`, `loc_counted`, `count1_by` (nếu trống) và gọi `syncGroupValuesForSheet_` cho nhóm bị ảnh hưởng. | `onEditTags_` |
| **D3** | `safeText_` luôn thêm dấu `'` gây dư dấu nháy trên ô đã định dạng văn bản `@`. | `safeText_(v, isPlainTextCol)`: bỏ qua tiền tố `'` khi ô đích đã có định dạng `@` (kiểm tra `getNumberFormat()` trong `saveTag`); vẫn áp dụng cho ô không phải `@` và dữ liệu xuất. Có test round-trip `"=1+1"`. | `safeText_`, `saveTag`, `runTests_` |
| **D4** | `ping` chưa trả `period`/`periodStatus`; rà soát chuỗi `"POSM"`. | `ping` trả `{ ok, app, version: APP_VERSION, period, periodStatus }`. Đã quét toàn bộ `Code.gs`: không còn chuỗi `"POSM"` hay `"PIN mẫu"`. | `ping` |
| **D5** | `buildDashboard` thiếu bảng `THEO DỰ ÁN` và dòng `Thiếu SL hệ thống`. | Khôi phục bảng `THEO DỰ ÁN` và chỉ số `Thiếu SL hệ thống` trên sheet `Tổng quan`. | `buildDashboard` |
| **D6** | Chưa có tài liệu quy trình xử lý khi mất `PIN_PEPPER`. | **Quy trình sao lưu / khôi phục `PIN_PEPPER`:** `PIN_PEPPER` và `TOKEN_HMAC_SECRET` nằm trong `ScriptProperties` (không lưu trong Sheet). Quản trị cần sao lưu giá trị `PIN_PEPPER` vào kho mật khẩu nội bộ ngay sau lần chạy `Migrate` đầu tiên. **Nếu mất `PIN_PEPPER`:** toàn bộ hash PIN cũ không còn khớp — khắc phục bằng cách chạy lại `Migrate` để sinh pepper dự phòng rồi dùng menu `Thẻ kiểm đếm → Quản trị → ➕ Thêm / đặt lại PIN` cấp lại PIN mới cho từng người dùng (token cũ cũng tự vô hiệu). | Tài liệu vận hành (`CHANGELOG.md`) |
| **E1** | Yêu cầu sinh QR nội bộ không phụ thuộc dịch vụ ngoài. | **Giải trình kỹ thuật:** Google Sheets `=IMAGE()` không hỗ trợ `data:` URI trong công thức ô, còn Apps Script không có bộ mã hóa PNG chuẩn sẵn (việc nhúng cả QR encoder + zlib/deflate + CRC32 PNG bằng JS thuần làm phình mã và dễ vượt giới hạn thời gian). Vì vậy giữ `qr_mode = drive_cache` làm mặc định (gọi `UrlFetchApp.fetchAll` theo lô 20 **chỉ 1 lần** khi tạo thẻ, lưu vĩnh viễn ảnh PNG trong thư mục Drive riêng `Kiểm đếm - Ảnh QR - <sid8>`), kèm dự phòng `qr_mode = external` (`qrserver`) cấu hình qua sheet `Cấu hình`. | `runPrintQR_`, `qrFolderForSpreadsheet_` |

### Yêu cầu FE (cho lượt cập nhật FE tiếp theo)

| Mức độ | File FE | Thay đổi cần làm | Lý do |
|---|---|---|---|
| **Cao** | `js/api.js` (`askChangePin`) | Khi `run('changePin', oldPin, newPin)` trả `r.token`, cập nhật ngay `state.session.token = r.token` và lưu lại phiên. | Từ 2.1.0 (A3), đổi PIN đổi `pv` nên token cũ lập tức vô hiệu; nếu FE không lưu `r.token` thì request ngay sau đó sẽ bị đẩy về màn hình đăng nhập. |
| **Cao** | `js/views/tag.js` (`save`) | Khi thẻ đã có `qty_counted` và người dùng sửa sang giá trị khác, yêu cầu nhập lý do (`reason`) trước khi gọi `saveTag`. | Từ 2.1.0 (A6), BE từ chối đổi số đã đếm nếu thiếu `reason` hoặc không phải `count1_by`/`recount_any`. |
| **Trung bình** | `js/views/tag.js`, `js/views/list.js` | Tận dụng `tag.count2_state` / `tag.group_needs2` trả trực tiếp từ `clean_` để hiển thị chính xác trạng thái nhóm nhiều thẻ. | Đồng bộ máy trạng thái nhóm (B1–B4). |
| **Thấp** | `js/api.js` (`checkPing`) | Đọc thêm `r.period` và `r.periodStatus` từ `ping()` (FE 2.1.0 đã có sẵn nhánh hỗ trợ). | Hiển thị trạng thái kỳ kiểm kê ngay trước khi đăng nhập (D4). |

### Hướng dẫn Migrate & Triển khai trên BẢN SAO trước (kèm kế hoạch quay lui)

1. **Tạo bản sao thử nghiệm:** Trong Google Drive, chọn **Tệp → Tạo bản sao** file Google Sheet hiện hành (đặt tên `[TEST 2.1.0] ...`).
2. **Cập nhật mã trên bản sao:** Mở **Tiện ích mở rộng → Apps Script**, dán toàn bộ `backend/Code.gs` (2.1.0) và `backend/appsscript.json` (`timeZone: "Asia/Ho_Chi_Minh"`).
3. **Chạy kiểm thử tự động trong Editor:** Chọn hàm `runTests_` → bấm **Chạy (Run)** → xác nhận 26/26 `[PASS]` trong Execution Log. (Tùy chọn: chạy `loadTest_()` trên bản sao để đo tốc độ 5.000 thẻ.)
4. **Migrate & Đăng ký:** Tải lại Google Sheet bản sao → mở menu **Thẻ kiểm đếm 📱 → ⚙️ Bảo trì & Quản trị**:
   - Chạy **🔐 Đăng ký file vào ALLOWED_SHEETS**.
   - Chạy **📦 Chạy Migrate dữ liệu an toàn** (idempotent: tự sao lưu Drive, khởi tạo `PIN_PEPPER`/`TOKEN_HMAC_SECRET`, dọn `TOK_*`, thêm cột `Kỳ` vào `History`, đặt định dạng `@`).
   - Sao lưu giá trị `PIN_PEPPER` từ **Cài đặt dự án → Thuộc tính tập lệnh** vào kho mật khẩu nội bộ.
5. **Triển khai Web App:** Chọn **Triển khai → Quản lý các bản triển khai → Chỉnh sửa → Phiên bản mới → Triển khai**.
6. **Áp dụng lên bản chính thức:** Chỉ thực hiện sau khi kiểm thử thành công trên bản sao (đăng nhập 3 vai trò, đổi PIN, đếm nhóm 2 thẻ, khóa kỳ).
7. **Kế hoạch quay lui (Rollback):**
   - Trong Apps Script: **Triển khai → Quản lý các bản triển khai → chọn lại phiên bản triển khai cũ** (không đổi URL Web App).
   - Nếu cần khôi phục dữ liệu Sheet: mở bản sao lưu tự động do `Migrate` / `Khóa kỳ` tạo trong Google Drive. **Không xóa `ScriptProperties`** khi quay lui để tránh mất `PIN_PEPPER`.

---

# CHANGES — Rà soát và vá bảo mật Code.gs & FE (2.0.0)

## Phần A — Lỗi nghiêm trọng

| Mã | Hiện trạng | Cách sửa | Hàm / File ảnh hưởng |
|---|---|---|---|
| **A1** | `getTag`, `saveTag`, `saveCount2`, `approveDiff` và nhánh `conflict` trả `getHistory_()` nguyên bản, làm lộ `qty_system`, `IMPORT`, `CHỐT LẠI SUM` và số đếm lần 1 cho Nhân viên. | Thêm hàm thuần `historyForRole_(rows, tagObj, canViewSys, meName)`: loại bỏ các field hệ thống (`qty_system`, `qty_invent`, `variance`, `sum_locked_at`), action `IMPORT` / `CHỐT LẠI SUM`, và che `qty_counted`/`qty_count2` của người khác bằng `***` khi thẻ chờ đếm lần 2. | `historyForRole_`, `getTag`, `saveTag`, `saveCount2`, `approveDiff` (`Code.gs`) |
| **A2** | Token UUID lưu vào `ScriptProperties` (`TOK_*`), không kiểm tra `spreadsheetId` và không cập nhật ngay khi ngừng tài khoản / đổi vai trò. | Thay bằng token ký **HMAC-SHA256** (`signToken_` / `verifyToken_`), payload `{ name, role, sid, iat, exp }`, secret sinh ngẫu nhiên 1 lần lưu `ScriptProperties`. `tokenUser_` kiểm tra chữ ký hằng thời gian, hạn, `sid === getSS().getId()` và tra lại sheet `Người dùng` (cache 60s). `migrateAllMenu` dọn toàn bộ khóa `TOK_*` cũ. | `signToken_`, `verifyToken_`, `tokenUser_`, `getUsersMapCached_`, `migrateAllMenu` (`Code.gs`) |
| **A3** | Đăng nhập chỉ dùng PIN (có nguy cơ trùng PIN), băm SHA-256 không có pepper, không chặn PIN yếu, khóa sai PIN phụ thuộc `DEVICE_` client gửi lên. | `login(name, pin)` bắt buộc cả **Tên + PIN**; khóa 5 lần sai/10 phút theo tài khoản + bộ đếm sai toàn cục (`ScriptCache`). Băm PIN bằng **HMAC-SHA256 + pepper** (`PIN_PEPPER` trong `ScriptProperties`), so sánh hằng thời gian `constTimeEq_`, tự nâng cấp hash cũ khi đăng nhập thành công. Chặn PIN yếu (`isWeakPin_`) và chặn trùng PIN (`isPinDuplicate_`) trong `addUserMenu` & `changePin`. | `login`, `changePin`, `addUserMenu`, `hashPinV2_`, `verifyPinHash_`, `isWeakPin_`, `isPinDuplicate_` (`Code.gs`), `index.html`, `js/api.js` |
| **A4** | Giá trị người dùng nhập có thể bắt đầu bằng `=`, `+`, `-`, `@` gây Formula Injection khi ghi vào Google Sheet. | Thêm `safeText_(v)` thêm nháy đơn `'` cho chuỗi bắt đầu bằng `= + - @ \t \r`; áp dụng cho mọi trường văn bản, lý do, tên người dùng và `History`. Đặt định dạng `@` trong `formatTagSheet_` và `migrateAllMenu`. | `safeText_`, `saveTag`, `saveCount2`, `approveDiff`, `histRow_`, `formatTagSheet_`, `migrateAllMenu` (`Code.gs`) |
| **A5** | Phân quyền `GỠ THẺ` / `ĐẾM LẠI` dựa vào `p.action` do client gửi; `p.version` cho phép bỏ trống. | Trong `saveTag`, server tự suy luận hành động từ thay đổi thực tế (xóa `item_code`/`location` → `GỠ THẺ`; xóa `qty_counted` → `ĐẾM LẠI`), ép quyền & bắt buộc lý do. Bắt buộc `p.version` khi thẻ đã có `updated_at` (chỉ Giám sát được `forceOverwrite`). | `saveTag`, `doPost` (`Code.gs`), `js/api.js` |
| **A6** | Nhân viên vẫn có thể sửa `qty_counted` sau khi thẻ đã có `qty_count2` hoặc `approval_status`; `needs2_` trả `false` khi có `qty_count2`. | Tách rõ trạng thái `count2StateOf_`: `Chờ đếm lần 2`, `Chờ Giám sát duyệt`, `Đã duyệt`, `Đã duyệt (tự động)`, `Điều chỉnh`. Chặn sửa `qty_counted` khi không có quyền `approve_count2` và thẻ đã có `qty_count2` / `approval_status`. | `count2StateOf_`, `clean_`, `saveTag` (`Code.gs`), `js/views/tag.js` |
| **A7** | `migrateUsersSheet_()` bị gọi tự động trong `login()` và nhận diện bảng cũ chỉ bằng tiêu đề cột. | Gỡ khỏi `login()`. Chỉ chạy từ menu với `LockService` + sao lưu Drive trước `sh.clear()`. Nhận diện bảng đã băm bằng dữ liệu thực (`isUsersSheetAlreadyHashed_`: salt 16 ký tự + hash 64 hex). | `migrateUsersSheet_`, `isUsersSheetAlreadyHashed_`, `login` (`Code.gs`) |
| **A8** | File ảnh QR lưu chung 1 thư mục Drive theo tên `<tagId>.png`, dễ trùng khi nhiều spreadsheet dùng chung. | Đặt tên `<sid8>_<tagId>_<hash8>.png` lưu trong thư mục riêng `Kiểm đếm - Ảnh QR - <sid8>`. Thêm menu `cleanOrphanQrMenu` dọn ảnh mồ côi. | `qrFolderForSpreadsheet_`, `qrFileName_`, `runPrintQR_`, `cleanOrphanQrMenu` (`Code.gs`) |
| **A9** | `doGet` lộ tên sheet & cấu trúc; `doPost` mở bất kỳ `sheetId` nào. | `doGet` chỉ trả `"OK"`. Chuyển chẩn đoán sang `systemDiag` (yêu cầu `ADMIN` + token). Thêm kiểm tra `ALLOWED_SHEETS` (`isSheetAllowed_`) + menu `registerAllowedSheetMenu`. | `doGet`, `doPost`, `isSheetAllowed_`, `registerAllowedSheetMenu` (`Code.gs`) |

---

## Phần B — Logic nghiệp vụ

| Mã | Hiện trạng | Cách sửa | Hàm ảnh hưởng |
|---|---|---|---|
| **B1** | `needs2_` và công thức `COUNTIFS`/`SUMIFS` so thẻ đơn lẻ trên vị trí thô. | Dùng chung hàm thuần `evaluateGroupPure_` & `buildGroupStatsMap_` cho thẻ, `getTagListV2_`, `getDashboard`, `computeGroups_`, `buildReconcile`. Ghi giá trị nhóm (`grp_tags`, `grp_counted`, `grp_var`) trực tiếp từ code theo `normLoc_` (`syncGroupValuesForSheet_`) thay cho `COUNTIFS`/`SUMIFS` — nhẹ hơn, chính xác hơn và tránh `#ERROR!`. | `evaluateGroupPure_`, `buildGroupStatsMap_`, `syncGroupValuesForSheet_`, `writeFormulas_` |
| **B2** | `saveCount2` so trùng người qua `updated_by` (dễ bị ghi đè khi sửa ghi chú/ảnh); `accept` không kiểm tra trạng thái. | Thêm cột `count1_by`. `saveCount2` chặn trùng người dựa trên `count1_by`; `accept` chỉ hợp lệ khi `Chờ Giám sát duyệt` hoặc lần 2 trong ngưỡng; lần 2 trong ngưỡng tự chốt `Đã duyệt (tự động)` và lưu cả lần 1 & lần 2 vào History. | `saveCount2`, `saveTag`, `clearCount2_` |
| **B3** | Mọi thẻ không khớp `Location+Code` đều gắn `Ngoài invent`, kể cả khi lỗi đọc pivot. | Phân biệt `Ngoài invent` (mã không có ở bất kỳ vị trí nào) vs `Sai vị trí so với invent` (mã có ở vị trí khác); nếu `readPivot_` lỗi thì không gắn cờ và trả `pivotWarning`. | `saveTag` |
| **B4** | `readPivot_` dùng `Number()` lỗi với `"1,200"`; 1 dự án lỗi làm dừng toàn bộ `importFromPivot`; không hiện `allWarn`. | Dùng `toNum_` trong `readPivot_`; gộp phân tích tiêu đề vào `parsePivotHeader_`; bỏ qua dự án lỗi vẫn nhập các dự án hợp lệ; hiển thị `allWarn` trong thông báo. | `parsePivotHeader_`, `validatePivot_`, `readPivot_`, `importFromPivot` |
| **B5** | `cols_` thêm cột mới chưa cập nhật công thức phụ thuộc. | Khi thêm cột tùy chọn mới, định dạng chuẩn và gọi `writeFormulas_` cho toàn bộ dòng hiện có. | `cols_` |
| **B6** | `acceptInventMenu` chốt từng thẻ lẻ, không kiểm tra kỳ khóa / quyền, không xóa cache Dashboard. | Kiểm tra kỳ khóa & `requireMenuRole_('ADMIN')`, chốt SUM theo **nhóm** (mọi thẻ cùng nhóm chung SUM), gọi `clearDashCache_()` ở cả `acceptInventMenu` và `importFromPivot`. | `acceptInventMenu`, `importFromPivot` |
| **B7** | `lockPeriodMenu` chưa cảnh báo tồn đọng; `History` thiếu cột Kỳ; `onEditTags_` vẫn cho sửa sau khi khóa kỳ và nuốt lỗi. | `lockPeriodMenu` đếm thẻ chưa đếm/chờ lần 2/chờ duyệt + xác nhận 2 lần + ghi History. Thêm cột `Kỳ` vào `History` (migrate an toàn). `onEditTags_` khôi phục `e.oldValue` khi kỳ đã khóa, ghi cảnh báo & log lỗi vào `Logger` + `Nhật ký bảo mật`. `openNewPeriodMenu` cảnh báo nếu kỳ cũ chưa khóa. | `lockPeriodMenu`, `openNewPeriodMenu`, `onEditTags_`, `histRow_`, `migrateAllMenu` |
| **B8** | `historyCheckLines_` xóa "dòng cuối" không có lock, dễ xóa nhầm dữ liệu thật. | Bọc `LockService`, ghi dòng test với ID duy nhất `TEST-<uuid>` và xóa đúng dòng có ID đó bằng `TextFinder`. | `historyCheckLines_` |
| **B9** | Chưa giới hạn độ dài chuỗi và chưa kiểm tra regex/trần số lượng ở server. | Thêm `validateQtyInput_` (chặn chữ/phép tính/số âm, kiểm `allow_decimal` & `max_qty`) và `limitLen_` cho mọi trường chữ. | `validateQtyInput_`, `limitLen_`, `saveTag`, `saveCount2`, `approveDiff` |
| **B10** | Thiếu `LockService` cho tạo thẻ, in QR và đánh dấu đã in. | Bọc `LockService` cho `createTags_`, `runPrintQR_`, `markTagsPrinted_`. | `createTags_`, `runPrintQR_`, `markTagsPrinted_` |

---

## Phần C, D, E — Hiệu năng, Cải tiến & Dọn dẹp

- **C1–C6:** `findTag_` dùng `TextFinder` + cache chỉ số đọc đúng 1 dòng; `getHistory_` đọc theo khối 500 dòng từ cuối lên; `getDashboard` đọc toàn bộ thẻ 1 lần duy nhất; đo dung lượng cache thực bằng byte (`Utilities.newBlob(s).getBytes().length`), rút gọn `diffs` <= 300 dòng kèm `getDashboardDiffs` khi xuất Excel; `runPrintQR_` dùng `UrlFetchApp.fetchAll` theo lô 20 và dừng an toàn trước 4.5 phút; `saveTag` ghi theo lô `setValues`.
- **D1–D6:** Chế độ `drive_cache` (kèm `external` dự phòng); `requireMenuRole_` kiểm tra vai trò theo email trên menu Sheet; `login` trả mảng `permissions`; `uploadPhoto` kiểm tra magic bytes JPEG + giới hạn 2MB thực + giữ riêng tư (không đặt `ANYONE_WITH_LINK`) và phục vụ qua `getPhoto(tagId)` có token; thêm 5 tham số cấu hình (`max_qty`, `allow_decimal`, `pin_min_length`, `token_ttl_hours`, `dash_cache_sec`); thêm sheet `Nhật ký bảo mật` (`logSecurity_`).
- **E:** Xóa `CFG.EDIT_PIN`, `requirePin`, các hàm mồ côi không có trong menu; bỏ thông báo nhắc "PIN mẫu" trong `setup()`; chuẩn hóa `qrCheckLine_` dùng `?p=&j=&t=`; đọc `max_create` từ `Cấu hình`; tạo `appsscript.json` với `timeZone: "Asia/Ho_Chi_Minh"`; thêm JSDoc và `runTests_()`.

---

## Yêu cầu FE (đã đồng bộ sẵn trong repo)

| File FE | Hàm / Thành phần | Thay đổi đã thực hiện |
|---|---|---|
| `index.html` | `#loginBox` | Thêm ô nhập `#loginName` (Tên tài khoản) bắt buộc đi cùng `#loginPin`. |
| `js/store.js` | `can(perm)` | Ưu tiên kiểm tra từ `state.session.permissions` do BE `login()` trả về. |
| `js/api.js` | `askLogin`, `syncOne`, `sync` | Gửi `run('login', name, pin)`, lưu `lastUser` + `permissions`; gửi `forceOverwrite: true` khi Giám sát chọn ghi đè conflict. |
| `js/ui.js` | `openLightbox` | Gọi `run('getPhoto', tagId)` qua API có token khi URL là `drive:<fileId>` (không mở link công khai). |
| `js/views/tag.js` | `applyMode`, `showPhoto` | Khóa sửa số lần 1 đối với Nhân viên khi thẻ đã có đếm lần 2 / trạng thái duyệt; dùng `count1_by` xác định thẻ của chính mình; truyền `state.tagId` vào `openLightbox`. |
| `js/views/dash.js` | `btnCsv.onclick` | Khi `diffsTruncated === true`, gọi `run('getDashboardDiffs', dashState.proj)` tải đủ toàn bộ danh sách lệch trước khi xuất Excel. |
