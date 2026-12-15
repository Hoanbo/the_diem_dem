/**
 * Mẫu cấu hình Frontend (commit vào Git, không chứa URL/ID thật).
 * Sao chép thành js/config.js và điền URL Web App Apps Script của bạn.
 */
export const CONFIG = {
  APP_NAME: 'Hệ thống Thẻ Kiểm Đếm QR',
  FE_VERSION: '2.1.0',
  API_URL: 'https://script.google.com/macros/s/<DEPLOY_ID>/exec',
  DEFAULT_SHEET_ID: '', // Để trống: bắt buộc mở qua link QR (?p=<sheetId>)
  MAX_IMAGE_PX: 1280,
  IMAGE_QUALITY: 0.7,
  DASH_REFRESH_MS: 60000,
  MAX_OFFLINE_QUEUE: 50,
  IDLE_TIMEOUT_MIN: 30
};
