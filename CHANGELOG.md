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
