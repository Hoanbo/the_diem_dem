# IMAGES_TODO — Danh sách ảnh chụp màn hình Google Sheet cần bổ sung thủ công

Toàn bộ **10 ảnh màn hình Web App (`2.1.2`)** đã được chụp mới tự động bằng Playwright với dữ liệu mẫu sạch (tại `docs/images_212/`) và chèn trực tiếp vào `docs/02_Huong_Dan_Van_Hanh.docx`.

Các ảnh chụp trực tiếp trong **Google Sheet / Apps Script** (không tự động hóa qua đăng nhập Google và các ảnh cũ bị loại vì lộ email cá nhân / tên cũ) cần chụp thủ công nếu muốn bổ sung vào Tài liệu 02 (Phần C) và Tài liệu 03:

1. **`docs/images_212/sheet_01_cau_hinh.png`**
   - **Vị trí:** Tab `Cấu hình` trong Google Sheet.
   - **Trạng thái:** Hiển thị đủ 16 khóa từ `version` đến `qr_mode`.
   - **Lưu ý bảo mật:** Không cần che (không chứa bí mật).
2. **`docs/images_212/sheet_02_nguoi_dung.png`**
   - **Vị trí:** Tab `Người dùng` (7 cột: `Tên | Salt | PIN băm (HMAC) | Vai trò | Trạng thái | Bắt buộc đổi PIN | Email`).
   - **Lưu ý bảo mật:** Che hoặc dùng tên/email giả lập (`admin@example.com`), không để lộ email thật.
3. **`docs/images_212/sheet_03_menu_admin.png`**
   - **Vị trí:** Thanh menu `Thẻ kiểm đếm 📱` khi mở bằng tài khoản `ADMIN` (mở menu con `⚙️ Bảo trì & Quản trị` 12 nút và `📅 Kỳ kiểm kê`).
4. **`docs/images_212/sheet_04_uy_quyen_oauth.png`**
   - **Vị trí:** 4 bước cấp quyền Google OAuth lần đầu trên dự án đã đổi tên trung tính `Hệ thống Thẻ Kiểm Đếm QR`.
   - **Lưu ý bảo mật:** Che địa chỉ email cá nhân và ID file trên thanh địa chỉ trước khi lưu ảnh.
5. **`docs/images_212/sheet_05_deploy_webapp.png`**
   - **Vị trí:** Hộp thoại `Apps Script → Triển khai → Quản lý các bản triển khai → Phiên bản mới`.
   - **Lưu ý bảo mật:** Che phần ID triển khai và URL `/exec` thật.
