"""
chup_anh.py — Script tự động chụp ảnh màn hình giao diện web (FE) và vẽ sơ đồ luồng
cho tài liệu "Hệ thống Thẻ Kiểm Đếm QR" (phiên bản v3).

Cách cài đặt:
    pip install playwright
    playwright install chromium

Cách chạy (mặc định chụp từ http://localhost:5505):
    python chup_anh.py

Hoặc chụp trực tiếp từ bản deploy Netlify:
    set BASE_URL=https://inventcard.netlify.app
    python chup_anh.py
"""

import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_URL = os.environ.get("BASE_URL", "http://localhost:5505").rstrip("/")
SHEET_ID = os.environ.get("SHEET_ID", "1bSWcEmlgTi0MV56LL_UEeBNK-gqzEjPsynYmvkZc-4Q")
PIN_COUNTER = os.environ.get("PIN_COUNTER", "1234")
PIN_SUPERVISOR = os.environ.get("PIN_SUPERVISOR", "9999")
OUT_DIR = Path(__file__).resolve().parent.parent / "docs" / "images"

MOBILE_VP = {"width": 390, "height": 844}
DESKTOP_VP = {"width": 1280, "height": 900}


def launch_browser(p):
    """Ưu tiên dùng Chrome có sẵn trên máy; nếu không có thì dùng Chromium của Playwright."""
    try:
        return p.chromium.launch(channel="chrome", headless=True)
    except Exception:
        return p.chromium.launch(headless=True)


def login_with_pin(page, pin: str):
    """Mở hộp đăng nhập (nếu chưa mở), nhập PIN và chờ đóng hộp thoại."""
    page.wait_for_timeout(400)
    if not page.locator("#loginBox").is_visible():
        if page.locator("#btnLogout").is_visible():
            page.locator("#btnLogout").click()
            page.wait_for_timeout(300)
        if page.locator("#btnLogin").is_visible():
            page.locator("#btnLogin").click()
    page.wait_for_selector("#loginBox", state="visible", timeout=10000)
    page.fill("#loginPin", pin)
    page.click("#loginOk")
    page.wait_for_selector("#loginBox", state="hidden", timeout=15000)
    page.wait_for_timeout(900)


def mask_sensitive(page):
    """Che ID Sheet thật nếu có hiển thị trong DOM hoặc thuộc tính văn bản."""
    page.evaluate(
        """(sid) => {
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            let n;
            while ((n = walker.nextNode())) {
                if (n.nodeValue && n.nodeValue.includes(sid)) {
                    n.nodeValue = n.nodeValue.replaceAll(sid, '<ID_SHEET>');
                }
            }
        }""",
        SHEET_ID,
    )


def render_flow_diagram(browser, out_path: Path):
    """Render sơ đồ luồng FE -> API -> Google Sheet bằng SVG sắc nét ra file PNG."""
    svg_html = """<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><style>
body { margin: 0; background: #ffffff; font-family: 'Segoe UI', Arial, sans-serif; }
</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="520" viewBox="0 0 1120 520">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1b365d"/>
    </marker>
    <marker id="arrow-blue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0b6bcb"/>
    </marker>
    <marker id="arrow-orange" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#c25e00"/>
    </marker>
    <filter id="sh" x="-4%" y="-4%" width="108%" height="112%">
      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0f172a" flood-opacity="0.08"/>
    </filter>
  </defs>

  <!-- Title -->
  <rect x="0" y="0" width="1120" height="520" fill="#f8fafc" rx="12"/>
  <text x="560" y="34" text-anchor="middle" font-size="18" font-weight="700" fill="#1b365d">
    Sơ đồ luồng dữ liệu: Giao diện Web (SPA) → Apps Script API → Google Sheet &amp; Drive
  </text>

  <!-- Column 1: FE -->
  <rect x="24" y="56" width="320" height="436" rx="12" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5" filter="url(#sh)"/>
  <rect x="24" y="56" width="320" height="38" rx="12" fill="#0b6bcb"/>
  <rect x="24" y="80" width="320" height="14" fill="#0b6bcb"/>
  <text x="184" y="80" text-anchor="middle" font-size="14" font-weight="700" fill="#ffffff">1. Giao diện Web (Netlify / SPA)</text>

  <rect x="44" y="112" width="280" height="62" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="56" y="133" font-size="13" font-weight="700" fill="#1e3a8a">🔐 Đăng nhập PIN &amp; Phân quyền</text>
  <text x="56" y="151" font-size="11.5" fill="#334155">COUNTER: Trang chủ dự án, Danh sách, Thẻ</text>
  <text x="56" y="166" font-size="11.5" fill="#334155">SUPERVISOR: + Hero điều hành, Dashboard</text>

  <rect x="44" y="188" width="280" height="78" rx="8" fill="#f0fdf4" stroke="#86efac"/>
  <text x="56" y="209" font-size="13" font-weight="700" fill="#166534">⚡ SPA Router + SWR Cache</text>
  <text x="56" y="227" font-size="11.5" fill="#334155">• Chuyển trang 0ms (History API)</text>
  <text x="56" y="242" font-size="11.5" fill="#334155">• Cache localStorage tách theo sheetId</text>
  <text x="56" y="257" font-size="11.5" fill="#334155">• Hiện ngay dữ liệu cũ, tải mới ở nền</text>

  <rect x="44" y="280" width="280" height="82" rx="8" fill="#fff7ed" stroke="#fdba74"/>
  <text x="56" y="301" font-size="13" font-weight="700" fill="#9a3412">📶 Hàng đợi Offline (#syncModal)</text>
  <text x="56" y="319" font-size="11.5" fill="#334155">• Mất mạng → Lưu tạm vào localStorage</text>
  <text x="56" y="334" font-size="11.5" fill="#334155">• Có mạng → Tự đẩy lại từng thẻ</text>
  <text x="56" y="349" font-size="11.5" fill="#334155">• Xung đột version → Chọn Ghi đè / Xóa</text>

  <rect x="44" y="376" width="280" height="96" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="56" y="397" font-size="13" font-weight="700" fill="#0f172a">📱 Thao tác kho &amp; Giám sát</text>
  <text x="56" y="415" font-size="11.5" fill="#334155">• Quét QR, Tính thùng/lẻ, Sticky Bar</text>
  <text x="56" y="430" font-size="11.5" fill="#334155">• Chụp ảnh → Lightbox xem phóng to</text>
  <text x="56" y="445" font-size="11.5" fill="#334155">• Dashboard lọc dự án + Xuất Excel (.xlsx)</text>
  <text x="56" y="460" font-size="11.5" fill="#334155">• Service Worker (sw.js) cache tĩnh</text>

  <!-- Column 2: API -->
  <rect x="404" y="56" width="312" height="436" rx="12" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5" filter="url(#sh)"/>
  <rect x="404" y="56" width="312" height="38" rx="12" fill="#1b365d"/>
  <rect x="404" y="80" width="312" height="14" fill="#1b365d"/>
  <text x="560" y="80" text-anchor="middle" font-size="14" font-weight="700" fill="#ffffff">2. Apps Script Web App (BE.gs)</text>

  <rect x="424" y="112" width="272" height="66" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="436" y="133" font-size="13" font-weight="700" fill="#1e3a8a">doPost(e) — Điều phối API JSON</text>
  <text x="436" y="151" font-size="11.5" fill="#334155">Nhận { fn, args, sheetId, token }</text>
  <text x="436" y="166" font-size="11.5" fill="#334155">Kiểm tra tokenCache (12 giờ) &amp; vai trò</text>

  <rect x="424" y="192" width="272" height="92" rx="8" fill="#fefce8" stroke="#fde047"/>
  <text x="436" y="213" font-size="13" font-weight="700" fill="#854d0e">🔒 Khóa &amp; Kiểm tra toàn vẹn</text>
  <text x="436" y="231" font-size="11.5" fill="#334155">• LockService (15s) chống ghi đè đồng thời</text>
  <text x="436" y="246" font-size="11.5" fill="#334155">• So sánh version (Optimistic Lock)</text>
  <text x="436" y="261" font-size="11.5" fill="#334155">• Sai PIN 5 lần → Khóa 10 phút</text>
  <text x="436" y="276" font-size="11.5" fill="#334155">• Đếm mù (BLIND) &amp; Lệch &gt;2% → Đếm lần 2</text>

  <rect x="424" y="298" width="272" height="174" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="436" y="319" font-size="13" font-weight="700" fill="#0f172a">⚙️ Các hàm xử lý chính</text>
  <text x="436" y="339" font-size="11.5" fill="#334155">• login(pin) — Xác thực &amp; cấp token</text>
  <text x="436" y="357" font-size="11.5" fill="#334155">• getProjects() / listTags(proj)</text>
  <text x="436" y="375" font-size="11.5" fill="#334155">• getTag(tag) / saveTag(p)</text>
  <text x="436" y="393" font-size="11.5" fill="#334155">• saveCount2(p) — Lưu số đếm lần 2</text>
  <text x="436" y="411" font-size="11.5" fill="#334155">• uploadPhoto(p) — Lưu Drive + Share View</text>
  <text x="436" y="429" font-size="11.5" fill="#334155">• getDashboard(proj) — Tổng hợp theo dự án</text>
  <text x="436" y="447" font-size="11.5" fill="#334155">  (KPI, Donut, Dãy-Tầng, 14 ngày, Top lệch)</text>

  <!-- Column 3: Google Sheet & Drive -->
  <rect x="776" y="56" width="320" height="436" rx="12" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5" filter="url(#sh)"/>
  <rect x="776" y="56" width="320" height="38" rx="12" fill="#0f766e"/>
  <rect x="776" y="80" width="320" height="14" fill="#0f766e"/>
  <text x="936" y="80" text-anchor="middle" font-size="14" font-weight="700" fill="#ffffff">3. Google Sheet &amp; Google Drive</text>

  <rect x="796" y="112" width="280" height="62" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="808" y="133" font-size="13" font-weight="700" fill="#115e59">👤 Sheet Người dùng [MỚI]</text>
  <text x="808" y="151" font-size="11.5" fill="#334155">Tên | PIN | Vai trò | Hoạt động (x)</text>
  <text x="808" y="166" font-size="11.5" fill="#334155">Nguồn xác thực duy nhất cho login(pin)</text>

  <rect x="796" y="188" width="280" height="74" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="808" y="209" font-size="13" font-weight="700" fill="#115e59">📋 Sheet Tags &lt;DỰ ÁN&gt;</text>
  <text x="808" y="227" font-size="11.5" fill="#334155">Lưu vị trí, SL đếm, SL lần 2, version,</text>
  <text x="808" y="242" font-size="11.5" fill="#334155">link ảnh, ghi chú, người sửa, SUM chốt</text>

  <rect x="796" y="276" width="280" height="62" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="808" y="297" font-size="13" font-weight="700" fill="#115e59">🕒 Sheet History &amp; Đối soát</text>
  <text x="808" y="315" font-size="11.5" fill="#334155">Ghi mọi lần sửa (web &amp; tay), không xóa</text>
  <text x="808" y="330" font-size="11.5" fill="#334155">Tổng hợp bảng Tổng quan &amp; Đối soát</text>

  <rect x="796" y="352" width="280" height="120" rx="8" fill="#eef2ff" stroke="#a5b4fc"/>
  <text x="808" y="373" font-size="13" font-weight="700" fill="#3730a3">☁️ Google Drive (Thư mục Ảnh)</text>
  <text x="808" y="391" font-size="11.5" fill="#334155">• Lưu ảnh JPG nén từ điện thoại</text>
  <text x="808" y="406" font-size="11.5" fill="#334155">• Tự bật quyền ANYONE_WITH_LINK</text>
  <text x="808" y="421" font-size="11.5" fill="#334155">  (VIEW) để Lightbox hiển thị ngay</text>
  <text x="808" y="436" font-size="11.5" fill="#334155">• Lưu URL ảnh về cột photo_url</text>
  <text x="808" y="451" font-size="11.5" fill="#334155">  trong sheet Tags tương ứng</text>

  <!-- Arrows FE <-> API -->
  <line x1="344" y1="145" x2="400" y2="145" stroke="#0b6bcb" stroke-width="2.2" marker-end="url(#arrow-blue)"/>
  <text x="372" y="137" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0b6bcb">POST</text>
  <line x1="404" y1="168" x2="348" y2="168" stroke="#1b365d" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#arrow)"/>
  <text x="374" y="182" text-anchor="middle" font-size="10.5" fill="#1b365d">JSON</text>

  <line x1="344" y1="322" x2="400" y2="322" stroke="#c25e00" stroke-width="2.2" marker-end="url(#arrow-orange)"/>
  <text x="372" y="314" text-anchor="middle" font-size="10" font-weight="700" fill="#c25e00">Sync</text>

  <!-- Arrows API <-> Sheet/Drive -->
  <line x1="716" y1="145" x2="772" y2="145" stroke="#1b365d" stroke-width="2.2" marker-end="url(#arrow)"/>
  <line x1="716" y1="225" x2="772" y2="225" stroke="#1b365d" stroke-width="2.2" marker-end="url(#arrow)"/>
  <line x1="716" y1="308" x2="772" y2="308" stroke="#1b365d" stroke-width="2.2" marker-end="url(#arrow)"/>
  <line x1="716" y1="410" x2="772" y2="410" stroke="#0b6bcb" stroke-width="2.2" marker-end="url(#arrow-blue)"/>
  <text x="744" y="401" text-anchor="middle" font-size="10" font-weight="700" fill="#0b6bcb">Drive</text>
</svg>
</body></html>"""
    ctx = browser.new_context(viewport={"width": 1120, "height": 520}, device_scale_factor=2)
    page = ctx.new_page()
    page.set_content(svg_html)
    page.screenshot(path=str(out_path))
    ctx.close()
    print(f"[OK] {out_path.name}")


def render_exec_diagram(browser, out_path: Path):
    """Render sơ đồ quy trình vận hành (không dùng thuật ngữ IT) dành cho bản Sếp/Quản lý."""
    svg_html = """<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><style>
body { margin: 0; background: #ffffff; font-family: 'Segoe UI', Arial, sans-serif; }
</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="420" viewBox="0 0 1080 420">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1b365d"/>
    </marker>
    <filter id="sh" x="-4%" y="-4%" width="108%" height="112%">
      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0f172a" flood-opacity="0.08"/>
    </filter>
  </defs>
  <rect x="0" y="0" width="1080" height="420" fill="#f8fafc" rx="12"/>
  <text x="540" y="36" text-anchor="middle" font-size="18" font-weight="700" fill="#1b365d">
    Quy trình hoạt động tổng thể của Hệ thống Thẻ Kiểm Đếm QR
  </text>

  <rect x="28" y="64" width="300" height="324" rx="12" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5" filter="url(#sh)"/>
  <rect x="28" y="64" width="300" height="38" rx="12" fill="#0b6bcb"/>
  <rect x="28" y="88" width="300" height="14" fill="#0b6bcb"/>
  <text x="178" y="88" text-anchor="middle" font-size="14" font-weight="700" fill="#ffffff">1. Tại kho (Điện thoại nhân viên)</text>

  <rect x="48" y="120" width="260" height="66" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="60" y="142" font-size="13" font-weight="700" fill="#1e3a8a">🔑 Đăng nhập mã PIN riêng</text>
  <text x="60" y="161" font-size="12" fill="#334155">Tự nhận diện tên người kiểm kê</text>
  <text x="60" y="177" font-size="12" fill="#334155">và phân quyền Nhân viên / Giám sát</text>

  <rect x="48" y="200" width="260" height="76" rx="8" fill="#f0fdf4" stroke="#86efac"/>
  <text x="60" y="222" font-size="13" font-weight="700" fill="#166534">📱 Quét QR &amp; Nhập số thực tế</text>
  <text x="60" y="241" font-size="12" fill="#334155">• Đi kiểm theo từng Dãy – Tầng</text>
  <text x="60" y="257" font-size="12" fill="#334155">• Tính nhanh thùng/lẻ, chụp ảnh đối chứng</text>

  <rect x="48" y="290" width="260" height="76" rx="8" fill="#fff7ed" stroke="#fdba74"/>
  <text x="60" y="312" font-size="13" font-weight="700" fill="#9a3412">📶 Yên tâm khi kho yếu Wi-Fi</text>
  <text x="60" y="331" font-size="12" fill="#334155">• Mất mạng vẫn lưu tạm trên máy</text>
  <text x="60" y="347" font-size="12" fill="#334155">• Có mạng tự gửi bù, không mất số</text>

  <rect x="390" y="64" width="300" height="324" rx="12" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5" filter="url(#sh)"/>
  <rect x="390" y="64" width="300" height="38" rx="12" fill="#1b365d"/>
  <rect x="390" y="88" width="300" height="14" fill="#1b365d"/>
  <text x="540" y="88" text-anchor="middle" font-size="14" font-weight="700" fill="#ffffff">2. Tự động kiểm soát &amp; lưu trữ</text>

  <rect x="410" y="120" width="260" height="72" rx="8" fill="#fefce8" stroke="#fde047"/>
  <text x="422" y="142" font-size="13" font-weight="700" fill="#854d0e">🛡️ Chống ghi đè &amp; Sai sót</text>
  <text x="422" y="161" font-size="12" fill="#334155">• Hai người sửa cùng lúc sẽ có cảnh báo</text>
  <text x="422" y="177" font-size="12" fill="#334155">• Lệch vượt 2% tự yêu cầu Đếm lần 2</text>

  <rect x="410" y="206" width="260" height="72" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="422" y="228" font-size="13" font-weight="700" fill="#115e59">📊 Cập nhật Google Sheet tức thì</text>
  <text x="422" y="247" font-size="12" fill="#334155">• Ghi số đếm về đúng bảng từng dự án</text>
  <text x="422" y="263" font-size="12" fill="#334155">• Lưu đầy đủ lịch sử ai sửa, lúc nào</text>

  <rect x="410" y="292" width="260" height="74" rx="8" fill="#eef2ff" stroke="#a5b4fc"/>
  <text x="422" y="314" font-size="13" font-weight="700" fill="#3730a3">📷 Lưu ảnh lên Google Drive</text>
  <text x="422" y="333" font-size="12" fill="#334155">• Tự lưu ảnh bằng chứng kèm theo thẻ</text>
  <text x="422" y="349" font-size="12" fill="#334155">• Bấm xem phóng to ngay trên web</text>

  <rect x="752" y="64" width="300" height="324" rx="12" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5" filter="url(#sh)"/>
  <rect x="752" y="64" width="300" height="38" rx="12" fill="#0f766e"/>
  <rect x="752" y="88" width="300" height="14" fill="#0f766e"/>
  <text x="902" y="88" text-anchor="middle" font-size="14" font-weight="700" fill="#ffffff">3. Điều hành &amp; Báo cáo (Giám sát)</text>

  <rect x="772" y="120" width="260" height="72" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="784" y="142" font-size="13" font-weight="700" fill="#1e3a8a">📈 Theo dõi tiến độ trực tiếp</text>
  <text x="784" y="161" font-size="12" fill="#334155">• Xem % hoàn thành theo từng dự án</text>
  <text x="784" y="177" font-size="12" fill="#334155">• Bản đồ kệ: biết ngay dãy nào chưa xong</text>

  <rect x="772" y="206" width="260" height="72" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="784" y="228" font-size="13" font-weight="700" fill="#991b1b">⚠️ Xử lý hàng lệch nhanh</text>
  <text x="784" y="247" font-size="12" fill="#334155">• Lọc nhanh Top hàng thiếu / hàng thừa</text>
  <text x="784" y="263" font-size="12" fill="#334155">• Duyệt trực tiếp danh sách đếm lần 2</text>

  <rect x="772" y="292" width="260" height="74" rx="8" fill="#f0fdf4" stroke="#86efac"/>
  <text x="784" y="314" font-size="13" font-weight="700" fill="#166534">📥 Xuất báo cáo Excel 1 chạm</text>
  <text x="784" y="333" font-size="12" fill="#334155">• Tải ngay file Excel danh sách lệch</text>
  <text x="784" y="349" font-size="12" fill="#334155">• Gửi báo cáo cho quản lý &amp; kế toán</text>

  <line x1="328" y1="226" x2="386" y2="226" stroke="#1b365d" stroke-width="2.6" marker-end="url(#arr)"/>
  <line x1="690" y1="226" x2="748" y2="226" stroke="#1b365d" stroke-width="2.6" marker-end="url(#arr)"/>
</svg>
</body></html>"""
    ctx = browser.new_context(viewport={"width": 1080, "height": 420}, device_scale_factor=2)
    page = ctx.new_page()
    page.set_content(svg_html)
    page.screenshot(path=str(out_path))
    ctx.close()
    print(f"[OK] {out_path.name}")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    home_url = f"{BASE_URL}/?p={SHEET_ID}"
    dash_only = "--dash-only" in sys.argv
    exec_only = "--exec-diagram" in sys.argv

    with sync_playwright() as p:
        browser = launch_browser(p)
        if exec_only:
            render_exec_diagram(browser, OUT_DIR / "9-1_so-do-luong-van-hanh.png")
            browser.close()
            return

        # --- 1. MOBILE FLOWS (390x844 @2x) ---
        if not dash_only:
            mctx = browser.new_context(viewport=MOBILE_VP, device_scale_factor=2)
            page = mctx.new_page()

            # 1a. Màn hình đăng nhập PIN
            page.goto(home_url, wait_until="networkidle")
            page.wait_for_selector("#projList a", timeout=25000)
            if page.locator("#btnLogin").is_visible():
                page.locator("#btnLogin").click()
                page.wait_for_selector("#loginBox", state="visible", timeout=5000)
                page.wait_for_timeout(300)
                mask_sensitive(page)
                page.screenshot(path=str(OUT_DIR / "4-1_dang-nhap-pin_mobile.png"))
                print("[OK] 4-1_dang-nhap-pin_mobile.png")

            # 1b. Trang chủ Nhân viên (COUNTER - PIN 1234)
            login_with_pin(page, PIN_COUNTER)
            page.wait_for_selector("#projList a", timeout=25000)
            page.wait_for_timeout(500)
            mask_sensitive(page)
            page.screenshot(path=str(OUT_DIR / "4-2_trang-chu-nhan-vien_mobile.png"))
            print("[OK] 4-2_trang-chu-nhan-vien_mobile.png")

            # 1c. Trang chủ Giám sát (SUPERVISOR - PIN 9999)
            login_with_pin(page, PIN_SUPERVISOR)
            page.wait_for_selector("#bossHero", state="visible", timeout=15000)
            page.wait_for_timeout(500)
            mask_sensitive(page)
            page.screenshot(path=str(OUT_DIR / "4-3_trang-chu-giam-sat_mobile.png"))
            print("[OK] 4-3_trang-chu-giam-sat_mobile.png")

            # 1d. Danh sách thẻ theo Dãy - Tầng (POSM)
            page.goto(f"{BASE_URL}/?p={SHEET_ID}&j=POSM", wait_until="networkidle")
            page.wait_for_selector("#listTable .trow", timeout=25000)
            page.wait_for_timeout(600)
            page.select_option("#sortBy", "loc")
            page.wait_for_timeout(400)
            mask_sensitive(page)
            page.screenshot(path=str(OUT_DIR / "4-4_danh-sach-the-tang_mobile.png"))
            print("[OK] 4-4_danh-sach-the-tang_mobile.png")

            # 1e. Chi tiết thẻ (POSM-00152) mở máy tính thùng/lẻ
            page.goto(f"{BASE_URL}/?p={SHEET_ID}&t=POSM-00152", wait_until="networkidle")
            page.wait_for_selector("#qty_counted", timeout=20000)
            page.wait_for_timeout(700)
            if page.locator("#btnCalcToggle").is_visible():
                page.locator("#btnCalcToggle").click()
                page.wait_for_timeout(250)
            mask_sensitive(page)
            page.screenshot(path=str(OUT_DIR / "4-5_chi-tiet-the_mobile.png"))
            print("[OK] 4-5_chi-tiet-the_mobile.png")

            # 1f. Hàng đợi Offline (#syncModal) với 1 thẻ chờ mẫu (không gửi thật lên Sheet)
            page.evaluate(
                """() => {
                    const sample = [{
                        id: 'demo-1',
                        p: {
                            tagId: 'POSM-00152',
                            action: 'Đếm',
                            fields: { location: 'R04-A-01', qty_counted: '475' }
                        },
                        err: 'Mất kết nối mạng (đang chờ gửi lại)'
                    }];
                    localStorage.setItem('queue', JSON.stringify(sample));
                    const btn = document.getElementById('sync');
                    if (btn) {
                        btn.textContent = '1 thẻ chờ đồng bộ';
                        btn.style.display = '';
                        btn.click();
                    }
                }"""
            )
            page.wait_for_timeout(400)
            if page.locator("#syncModal").is_visible():
                mask_sensitive(page)
                page.screenshot(path=str(OUT_DIR / "4-6_hang-doi-offline_mobile.png"))
                print("[OK] 4-6_hang-doi-offline_mobile.png")
            page.evaluate("() => localStorage.removeItem('queue')")
            mctx.close()

        # --- 2. DESKTOP DASHBOARD (1280x900) ---
        dctx = browser.new_context(viewport=DESKTOP_VP, device_scale_factor=2)
        dpage = dctx.new_page()
        dpage.goto(home_url, wait_until="networkidle")
        dpage.wait_for_selector("#projList a", timeout=25000)
        login_with_pin(dpage, PIN_SUPERVISOR)
        dpage.goto(f"{BASE_URL}/?p={SHEET_ID}&d=1", wait_until="networkidle")
        dpage.wait_for_selector("#dash .kpi-grid", timeout=25000)
        dpage.wait_for_timeout(800)
        mask_sensitive(dpage)
        dpage.screenshot(path=str(OUT_DIR / "7-1_dashboard-tong-quan_desktop.png"))
        print("[OK] 7-1_dashboard-tong-quan_desktop.png")

        # Cuộn xuống phần Bản đồ dãy kệ & Top nhóm lệch + nút Xuất Excel
        dpage.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
        dpage.wait_for_timeout(400)
        dpage.screenshot(path=str(OUT_DIR / "7-2_dashboard-top-lech_excel.png"))
        print("[OK] 7-2_dashboard-top-lech_excel.png")
        dctx.close()

        # --- 3. SƠ ĐỒ LUỒNG SVG -> PNG ---
        render_flow_diagram(browser, OUT_DIR / "9-1_so-do-luong-he-thong.png")
        render_exec_diagram(browser, OUT_DIR / "9-1_so-do-luong-van-hanh.png")

        browser.close()
    print(f"\nHoàn tất! Toàn bộ ảnh đã lưu tại: {OUT_DIR}")


if __name__ == "__main__":
    main()
