/**
 * tools/gen-config.mjs — Sinh js/config.js từ biến môi trường khi build trên Netlify.
 *
 * Biến môi trường hỗ trợ:
 *   API_URL           (bắt buộc trên Netlify) URL Web App Google Apps Script (/exec)
 *   APP_NAME          (tùy chọn) Tên ứng dụng
 *   FE_VERSION        (tùy chọn, mặc định '2.1.2')
 *   IDLE_TIMEOUT_MIN  (tùy chọn, mặc định 30)
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'js', 'config.js');

const apiUrl = (process.env.API_URL || '').trim();
if (!apiUrl) {
  if (fs.existsSync(OUT)) {
    console.log('[gen-config] Giữ nguyên js/config.js cục bộ (không có biến môi trường API_URL).');
    process.exit(0);
  }
  console.error('[gen-config] LỖI: Thiếu biến môi trường API_URL khi build (hãy khai báo trên Netlify Site settings → Environment variables).');
  process.exit(1);
}

const cfg = {
  APP_NAME: (process.env.APP_NAME || 'Hệ thống Thẻ Kiểm Đếm QR').trim(),
  FE_VERSION: (process.env.FE_VERSION || '2.1.2').trim(),
  API_URL: apiUrl,
  DEFAULT_SHEET_ID: '',
  MAX_IMAGE_PX: Number(process.env.MAX_IMAGE_PX) || 1280,
  IMAGE_QUALITY: Number(process.env.IMAGE_QUALITY) || 0.7,
  DASH_REFRESH_MS: Number(process.env.DASH_REFRESH_MS) || 60000,
  MAX_OFFLINE_QUEUE: Number(process.env.MAX_OFFLINE_QUEUE) || 50,
  IDLE_TIMEOUT_MIN: Number(process.env.IDLE_TIMEOUT_MIN) || 30
};

const content = `// Tự động sinh bởi tools/gen-config.mjs — không chỉnh tay\nexport const CONFIG = ${JSON.stringify(cfg, null, 2)};\n`;
fs.writeFileSync(OUT, content, 'utf8');
console.log('[gen-config] Đã sinh js/config.js thành công.');
