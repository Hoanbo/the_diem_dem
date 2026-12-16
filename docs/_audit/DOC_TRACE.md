# DOC_TRACE — Bảng truy vết khẳng định trong 3 tài liệu Word về Mã nguồn (`2.1.2`)

| Tài liệu & Mục | Khẳng định trong tài liệu | File / Hàm / Dòng mã nguồn xác minh |
|---|---|---|
| **Tài liệu 01 — Trang đầu** | Phiên bản `2.1.2` | `backend/Code.gs:12` (`APP_VERSION = '2.1.2'`), `js/config.example.js:7`, `tools/gen-config.mjs:29`, `sw.js:1` |
| **Tài liệu 01 — Mục 3** | Ma trận phân quyền 3 vai trò (`COUNTER`, `SUPERVISOR`, `ADMIN`) | `backend/Code.gs:56-70` (`PERMISSIONS`), `js/core.js:PERMISSIONS` |
| **Tài liệu 01 — Mục 3 & TL02 — Mục 2.1** | Chưa đăng nhập chỉ xem (read-only, đếm mù tuyệt đối) | `backend/Code.gs:doPost` (`PUBLIC_FNS`), `clean_` (`if (!ME_)`), `js/views/tag.js:applyMode` (`readOnly`) |
| **Tài liệu 01 — Mục 4 & TL03 — Mục 3** | Đếm mù bắt buộc, giới hạn 1 lần ghi/thẻ/vòng cho `COUNTER`, phản hồi `"Đã ghi nhận"` | `backend/Code.gs:clean_`, `historyForRole_`, `saveTag` (`rcdone_`), `saveCount2` (`c2done_`) |
| **Tài liệu 01 — Mục 4 & TL03 — Mục 3** | Máy trạng thái nhóm `evaluateGroupPure_`, `AUTO_OK`, `Điều chỉnh` bắt buộc `adjusted_qty`, hủy duyệt toàn nhóm | `backend/Code.gs:evaluateGroupPure_`, `resetGroupApprovalInMem_`, `approveDiff`, `saveTag`, `saveCount2` |
| **Tài liệu 01 — Mục 5 & TL02 — Mục 3** | Tỷ lệ khớp gồm nhóm khớp + nhóm tự duyệt trong ngưỡng (`AUTO_OK`); xuất Excel có cột `Trạng thái duyệt` | `backend/Code.gs:getDashboard`, `getDashboardDiffs`, `buildDashboard`; `js/views/dash.js:exportExcel`, `renderDash` |
| **Tài liệu 02 — Mục 2.1** | Đăng nhập Tên + PIN ≥ 6 số, đổi PIN lần đầu, chặn PIN yếu + ngày sinh `ddmmyy`, tự đăng xuất 30 phút | `backend/Code.gs:login`, `changePin`, `isWeakPin_`; `js/api.js:askLogin`, `askChangePin`; `js/app.js:resetIdleTimer` (`IDLE_TIMEOUT_MIN = 30`) |
| **Tài liệu 02 — Mục 2.5** | Hàng đợi offline tối đa 50 thẻ, gắn `userName` + `sheetId`, không gửi bằng token người khác | `js/core.js:partitionOfflineQueue`; `js/store.js:MAX_OFFLINE_QUEUE = 50`; `js/views/tag.js:doSave`; `js/api.js:syncOne`, `sync` |
| **Tài liệu 02 — Mục 2.6 & TL03 — Mục 3** | Đổi `item_code` / `location` trên thẻ đã đếm = `ĐẾM LẠI` (bắt buộc lý do, chỉ `count1_by` hoặc `recount_any`) | `backend/Code.gs:classifySaveAction_`, `saveTag` |
| **Tài liệu 02 — Mục 4 & TL03 — Mục 6** | Menu `onOpen()` ẩn/hiện theo vai trò email; `Bảo trì & Quản trị` có 12 nút; `protectUsersSheetMenu` ẩn & bảo vệ sheet `Người dùng` | `backend/Code.gs:currentSheetRole_`, `onOpen`, `requireMenuRole_`, `protectUsersSheetMenu`, `emergencyOpenMenuBypass_` |
| **Tài liệu 02 — Mục 5** | Thẻ giấy là dữ liệu chuẩn tại hiện trường, sau đó quét QR kiểm tra thông tin rồi kiểm đếm | Xác nhận nghiệp vụ trực tiếp của chủ sở hữu dự án (16/12/2026) |
| **Tài liệu 02 — Mục 7** | Trích nguyên văn các câu báo lỗi thật của hệ thống | `backend/Code.gs`: `login`, `changePin`, `doPost`, `acquireScriptLock_`, `saveTag`, `saveCount2`, `uploadPhoto`, `isSheetAllowed_`; `js/api.js:run` (`MAX_BUSY_RETRIES = 2`), `checkVersionSync` (`compareMajorMinor`) |
| **Tài liệu 03 — Mục 1 & 6** | Cấu hình Netlify (`gen-config.mjs`, CSP chặt, `Permissions-Policy: camera=(self)`, `/sw.js` `no-cache`) | `netlify.toml:1-18`, `tools/gen-config.mjs:1-41`, `sw.js:1-35` |
| **Tài liệu 03 — Mục 2** | 31 cột `TAG_KEYS`, 16 cột `HIST_HEADERS`, 7 cột `USER_HEADERS`, 16 khóa `DEFAULT_CONFIG_ROWS`, 5 cột `Nhật ký bảo mật` | `backend/Code.gs:DEFAULT_CONFIG_ROWS`, `TAG_KEYS`, `TAG_LABELS`, `HIST_HEADERS`, `USER_HEADERS`, `logSecurity_` |
| **Tài liệu 03 — Mục 5 & 6** | 19 `fn` trong `doPost`, `uploadPhoto`/`getPhoto` bảo mật riêng tư ≤ 2MB + xóa ảnh cũ, `setValuesSafe_`/`scanFormulas_` | `backend/Code.gs:doPost`, `uploadPhoto`, `getPhoto`, `isFileInFolder_`, `setValuesSafe_`, `setValueSafe_`, `scanFormulas_` |
| **Tài liệu 03 — Mục 8 & 9** | Cảnh báo bản sao mất `ScriptProperties` & đổi `sheetId`; số đo tải 5.000 thẻ / 10 đồng thời ghi rõ `"Chưa đo trên Google Sheet thật"` | `TEST_REPORT.md:Mục 3–4`, `backend/Code.gs:loadTest_`, `concurrencyTest_` |
