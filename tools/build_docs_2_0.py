"""
build_docs_2_0.py — Sinh bộ 3 tài liệu Word chuẩn (phiên bản 2.0.0):
  1. 01_Tom_Tat_Cho_Quan_Ly.docx    (Tối đa 3 trang, cho Ban quản lý)
  2. 02_Huong_Dan_Van_Hanh.docx     (Cho Nhân viên kiểm kê & Giám sát)
  3. 03_Phu_Luc_Ky_Thuat_IT.docx    (Cho IT & Quản trị hệ thống)

Tuân thủ:
- Không dùng từ "MỚI", "[MỚI]", "v3", "bản cũ/bản mới".
- Không khung giữ chỗ chụp màn hình.
- Không link Google Sheet thật, không PIN mẫu (dùng <LINK_SHEET>, <URL_WEB>).
- Bảng thuật ngữ thống nhất, mục lục, ngày cập nhật, người phụ trách.
"""

from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE_DIR = Path(__file__).resolve().parent.parent
IMG_DIR = BASE_DIR / "docs" / "images"
DOCS_OUT = BASE_DIR / "docs"
UPDATE_DATE = "15/12/2026"
OWNER = "<Tên người phụ trách / Bộ phận Kho & IT>"
VERSION = "2.0.0"

NAVY = RGBColor(0x1F, 0x3A, 0x5F)
BLUE = RGBColor(0x2F, 0x5D, 0x8C)
SLATE = RGBColor(0x47, 0x55, 0x69)


def new_doc():
    doc = docx.Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.65)
        sec.bottom_margin = Inches(0.65)
        sec.left_margin = Inches(0.75)
        sec.right_margin = Inches(0.75)
    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.line_spacing = 1.2
    normal.paragraph_format.space_after = Pt(5)
    return doc


def set_shading(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def set_borders(cell, color="CBD5E1", sz="4", left_color=None, left_sz=None):
    tcPr = cell._tc.get_or_add_tcPr()
    b = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), left_sz if (side == "left" and left_sz) else sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), left_color if (side == "left" and left_color) else color)
        b.append(el)
    tcPr.append(b)


def set_margins(cell, top=70, bottom=70, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    m = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        m.append(el)
    tcPr.append(m)


def add_title_block(doc, title, subtitle):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(title)
    r.bold = True
    r.font.size = Pt(18)
    r.font.color.rgb = NAVY

    p2 = doc.add_paragraph()
    p2.paragraph_format.space_after = Pt(6)
    r2 = p2.add_run(subtitle)
    r2.font.size = Pt(10.5)
    r2.font.color.rgb = SLATE

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = tbl.rows[0].cells[0]
    set_shading(c, "EFF6FF")
    set_borders(c, color="BFDBFE", sz="4", left_color="1D4ED8", left_sz="18")
    set_margins(c, top=80, bottom=80, left=140, right=140)
    pm = c.paragraphs[0]
    pm.paragraph_format.space_after = Pt(0)
    pm.add_run(f"Phiên bản: {VERSION}   |   Ngày cập nhật: {UPDATE_DATE}   |   Người phụ trách: {OWNER}\n").bold = True
    pm.add_run("Địa chỉ web: <URL_WEB>   |   File Google Sheet: <LINK_SHEET>")
    for run in pm.runs:
        run.font.size = Pt(9.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = NAVY
    return p


def add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = BLUE
    return p


def add_p(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4.5)
    p.paragraph_format.line_spacing = 1.2
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
    p.add_run(text)
    return p


def add_bullets(doc, items):
    for b, t in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3.5)
        p.paragraph_format.line_spacing = 1.18
        if b:
            rb = p.add_run(b)
            rb.bold = True
        p.add_run(t)


def add_table(doc, headers, rows):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        c = tbl.rows[0].cells[j]
        set_shading(c, "DCE8F5")
        set_borders(c)
        set_margins(c)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9.5)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = tbl.rows[i + 1].cells[j]
            set_borders(c)
            set_margins(c)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            r.font.size = Pt(9.5)
            if j == 0:
                r.bold = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_callout(doc, title, body, warn=False):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = tbl.rows[0].cells[0]
    set_shading(c, "FEF2F2" if warn else "EFF6FF")
    set_borders(c, color="FECACA" if warn else "BFDBFE", sz="4", left_color="DC2626" if warn else "2563EB", left_sz="18")
    set_margins(c, top=80, bottom=80, left=140, right=140)
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.18
    r1 = p.add_run(title + ": ")
    r1.bold = True
    r1.font.size = Pt(9.5)
    r1.font.color.rgb = RGBColor(0x99, 0x1B, 0x1B) if warn else RGBColor(0x1E, 0x40, 0xAF)
    r2 = p.add_run(body)
    r2.font.size = Pt(9.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(3)


def add_img(doc, fname, caption, width_in=5.5):
    ipath = IMG_DIR / fname
    if not ipath.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(ipath), width=Inches(width_in))
    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_after = Pt(7)
    rc = pc.add_run(caption)
    rc.italic = True
    rc.font.size = Pt(9)
    rc.font.color.rgb = SLATE


def add_two_imgs(doc, f1, c1, f2, c2, width_in=2.7):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, (fn, cap) in enumerate(((f1, c1), (f2, c2))):
        c = tbl.rows[0].cells[idx]
        set_margins(c, top=40, bottom=40, left=60, right=60)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        if (IMG_DIR / fn).exists():
            p.add_run().add_picture(str(IMG_DIR / fn), width=Inches(width_in))
        pc = c.add_paragraph()
        pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pc.paragraph_format.space_after = Pt(2)
        rc = pc.add_run(cap)
        rc.italic = True
        rc.font.size = Pt(8.8)
        rc.font.color.rgb = SLATE
    doc.add_paragraph().paragraph_format.space_after = Pt(3)


GLOSSARY_ROWS = [
    ["Thẻ (Tag)", "Phiếu kiểm kê có mã QR riêng (dạng <DỰ ÁN>-00001) dán trên pallet, thùng hoặc kệ hàng."],
    ["SUM", "Số lượng tồn kho sổ sách được chốt cho thẻ hoặc nhóm tại thời điểm kiểm kê."],
    ["Invent", "Bảng tồn kho nguồn xuất từ hệ thống quản lý kho, dán vào tab tồn kho của từng dự án."],
    ["Thực tế", "Số lượng hàng do nhân viên trực tiếp kiểm đếm ngoài kho và nhập trên web."],
    ["Chênh lệch", "Luôn tính bằng Thực tế − SUM. Số dương (+) là Thừa; số âm (−) là Thiếu; bằng 0 là Khớp."],
    ["Nhóm", "Tập hợp các thẻ cùng Dự án + Vị trí + Mã hàng. Khi nhóm có từ 2 thẻ trở lên, chênh lệch tính trên tổng nhóm."],
    ["Đếm mù", "Chế độ bắt buộc đối với Nhân viên: hệ thống ẩn toàn bộ SUM và chênh lệch để đảm bảo đếm khách quan."],
    ["Đếm lần 2", "Lượt kiểm lại độc lập bởi một người khác khi |Chênh lệch| vượt max(2% × SUM, 1 đơn vị)."],
    ["Ngoài invent", "Hàng thực tế có ngoài kho và đã đếm nhưng không có dòng tương ứng trong bảng tồn kho nguồn."],
    ["Kỳ kiểm kê", "Một đợt kiểm kê có mã kỳ, ngày bắt đầu, mốc cắt tồn kho (cut-off) và trạng thái Mở / Đã khóa."],
    ["DOD", "Tên mẫu phiếu kiểm đếm in giấy chuẩn (Stock Count Label DOD) dùng tại kho."]
]


# =============================================================================
# TÀI LIỆU 1: TÓM TẮT CHO QUẢN LÝ (TỐI ĐA 3 TRANG)
# =============================================================================
def build_doc_01_management():
    doc = new_doc()
    add_title_block(
        doc,
        "Hệ thống Thẻ Kiểm Đếm QR — Tóm tắt cho Quản lý",
        "Tài liệu tổng quan phục vụ điều hành, phân quyền và theo dõi kết quả kiểm kê kho."
    )

    add_h1(doc, "Mục lục")
    add_bullets(doc, [
        ("1. Mục đích và giá trị mang lại", ""),
        ("2. Bảng thuật ngữ thống nhất", ""),
        ("3. Vai trò và ma trận phân quyền", ""),
        ("4. Quy trình kiểm kê chuẩn 6 bước", ""),
        ("5. Chỉ số điều hành trên Bảng Tổng quan", ""),
        ("6. Rủi ro, giới hạn đã biết và đầu mối hỗ trợ", "")
    ])

    add_h1(doc, "1. Mục đích và giá trị mang lại")
    add_p(doc, "Hệ thống số hóa toàn bộ quy trình kiểm kê kho bằng mã QR trên từng thẻ hàng, giúp thay thế giấy bút và file rời.")
    add_bullets(doc, [
        ("Kiểm đếm khách quan: ", "Áp dụng đếm mù bắt buộc cho nhân viên và yêu cầu người thứ hai đếm lại độc lập khi lệch vượt ngưỡng."),
        ("Chốt số liệu minh bạch: ", "Đóng băng SUM tại thời điểm đếm, lưu đầy đủ lịch sử ai sửa lúc nào và khóa sổ kèm sao lưu tự động cuối kỳ."),
        ("Điều hành tức thì: ", "Giám sát xem tiến độ theo từng dự án, từng dãy kệ, hàng lệch và xuất báo cáo Excel chỉ bằng một thao tác.")
    ])

    add_h1(doc, "2. Bảng thuật ngữ thống nhất")
    add_table(doc, ["Thuật ngữ", "Định nghĩa thống nhất"], GLOSSARY_ROWS)

    add_h1(doc, "3. Vai trò và ma trận phân quyền")
    add_p(doc, "Mọi người dùng bắt buộc đăng nhập bằng mã PIN riêng (tối thiểu 6 chữ số). Quyền hạn được kiểm soát trực tiếp từ máy chủ.")
    add_table(
        doc,
        ["Nhóm chức năng", "Nhân viên", "Giám sát", "Quản trị"],
        [
            ["Xem thẻ, nhập số đếm, lưu, chụp ảnh", "Có", "Có", "Có"],
            ["Đếm lại thẻ của chính mình (có lý do)", "Có", "Có", "Có"],
            ["Đếm lần 2 (chỉ cho thẻ người khác đếm lần 1)", "Có", "Có", "Có"],
            ["Xem SUM, chênh lệch, Bảng Tổng quan, xuất Excel", "Không", "Có", "Có"],
            ["Duyệt đếm lần 2, duyệt chênh lệch, Gỡ thẻ, In lại thẻ", "Không", "Có", "Có"],
            ["Quản lý người dùng, thêm dự án, tạo thẻ, chốt lại SUM", "Không", "Không", "Có"],
            ["Đặt mốc cắt tồn kho, Khóa kỳ & Mở kỳ kiểm kê", "Không", "Không", "Có"]
        ]
    )

    add_h1(doc, "4. Quy trình kiểm kê chuẩn 6 bước")
    add_bullets(doc, [
        ("Bước 1 — Chuẩn bị kỳ: ", "Quản trị mở kỳ kiểm kê, đặt mốc cắt tồn kho, nạp bảng Invent và cấp mã PIN cho nhân sự."),
        ("Bước 2 — In và dán thẻ: ", "In phiếu QR theo từng dự án và dán lên pallet, thùng hoặc kệ hàng."),
        ("Bước 3 — Đếm thực tế (đếm mù): ", "Nhân viên đăng nhập PIN, quét QR, nhập số thực tế và chụp ảnh đối chứng khi cần."),
        ("Bước 4 — Đếm lần 2 độc lập: ", "Thẻ lệch vượt max(2% × SUM, 1 đơn vị) tự chuyển sang danh sách Đếm lần 2 cho người khác kiểm lại."),
        ("Bước 5 — Đối soát và duyệt lệch: ", "Giám sát theo dõi Bảng Tổng quan, duyệt chênh lệch, kiểm tra hàng Ngoài invent và xuất Excel."),
        ("Bước 6 — Khóa kỳ và sao lưu: ", "Quản trị bấm Khóa kỳ để ngừng mọi ghi nhận và tự động lưu bản sao toàn bộ dữ liệu vào Google Drive.")
    ])

    add_h1(doc, "5. Chỉ số điều hành trên Bảng Tổng quan")
    add_bullets(doc, [
        ("Tiến độ thẻ & Tỷ lệ khớp nhóm: ", "Theo dõi số thẻ đã đếm trên tổng thẻ đã gán và tỷ lệ nhóm khớp trên tổng nhóm đã chốt."),
        ("Tổng thừa (+) / Tổng thiếu (−): ", "Hiển thị tổng số lượng lệch theo quy ước Thực tế − SUM, bấm trực tiếp để lọc Top hàng lệch."),
        ("Cần xử lý & Cảnh báo: ", "Thống kê số thẻ cần đếm lần 2, thẻ bị đổi tồn kho sau khi đếm, hàng Ngoài invent và lượt sửa tay chưa rõ tài khoản."),
        ("Bản đồ dãy kệ & Xuất Excel: ", "Nhìn trực quan từng dãy – tầng đang còn tồn đọng và tải ngay file Excel danh sách lệch.")
    ])

    add_h1(doc, "6. Rủi ro, giới hạn đã biết và đầu mối hỗ trợ")
    add_bullets(doc, [
        ("Hạn mức Google: ", "Nền tảng Google Apps Script giới hạn khoảng 30 lượt xử lý đồng thời; khuyến nghị dưới 15–20 nhân sự lưu cùng một giây."),
        ("Sửa tay trong Google Sheet: ", "Chỉ Quản trị được quyền chỉnh sửa trực tiếp trên Sheet để tránh lệch số liệu hoặc mất dấu người thực hiện."),
        ("Chi tiết vận hành & kỹ thuật: ", "Xem Tài liệu 02 (Hướng dẫn vận hành) và Tài liệu 03 (Phụ lục kỹ thuật IT)."),
        ("Đầu mối hỗ trợ: ", f"{OWNER} — liên hệ khi cần cấp lại PIN, mở kỳ hoặc xử lý sự cố.")
    ])

    out = BASE_DIR / "01_Tom_Tat_Cho_Quan_Ly.docx"
    doc.save(str(out))
    print("[OK]", out.name)


# =============================================================================
# TÀI LIỆU 2: HƯỚNG DẪN VẬN HÀNH (NHÂN VIÊN & GIÁM SÁT)
# =============================================================================
def build_doc_02_operations():
    doc = new_doc()
    add_title_block(
        doc,
        "Hệ thống Thẻ Kiểm Đếm QR — Hướng dẫn Vận hành",
        "Hướng dẫn thao tác từng bước trên điện thoại và máy tính cho Nhân viên kiểm kê và Giám sát."
    )

    add_h1(doc, "Mục lục")
    add_bullets(doc, [
        ("1. Bảng thuật ngữ sử dụng", ""),
        ("2. Đăng nhập bằng mã PIN và đổi PIN lần đầu", ""),
        ("3. Thao tác kiểm đếm trên web cho Nhân viên", ""),
        ("4. Đếm lần 2 và xử lý các tình huống ngoại lệ", ""),
        ("5. Bảng Tổng quan và duyệt lệch cho Giám sát", ""),
        ("6. Quy chuẩn in và dán thẻ ngoài kho", ""),
        ("7. Bảng xử lý sự cố thường gặp", "")
    ])

    add_h1(doc, "1. Bảng thuật ngữ sử dụng")
    add_table(doc, ["Thuật ngữ", "Ý nghĩa"], GLOSSARY_ROWS)

    add_h1(doc, "2. Đăng nhập bằng mã PIN và đổi PIN lần đầu")
    add_p(doc, "Hệ thống yêu cầu đăng nhập bằng mã PIN cho mọi thao tác xem và nhập dữ liệu. Phân quyền chi tiết xem Tài liệu 01 — Mục 3.")
    add_bullets(doc, [
        ("Bước 1: ", "Mở địa chỉ web <URL_WEB> hoặc quét mã QR trên thẻ bằng camera điện thoại."),
        ("Bước 2: ", "Bấm nút Đăng nhập, nhập mã PIN được Quản trị cấp rồi bấm Xác nhận."),
        ("Bước 3 (lần đầu tiên): ", "Hệ thống yêu cầu đổi sang mã PIN cá nhân tối thiểu 6 chữ số. Nhập PIN cũ và PIN mới hai lần rồi bấm Lưu."),
        ("Khóa an toàn: ", "Nhập sai mã PIN 5 lần liên tiếp sẽ tạm khóa đăng nhập trong 10 phút. Phiên đăng nhập có hiệu lực 12 giờ.")
    ])
    add_two_imgs(
        doc,
        "4-1_dang-nhap-pin_mobile.png", "Hình 1: Màn hình nhập mã PIN đăng nhập",
        "4-2_trang-chu-nhan-vien_mobile.png", "Hình 2: Trang chủ của Nhân viên kiểm kê"
    )

    add_h1(doc, "3. Thao tác kiểm đếm trên web cho Nhân viên")
    add_h2(doc, "3.1. Chọn dự án và duyệt danh sách theo Dãy – Tầng")
    add_bullets(doc, [
        ("Chọn dự án: ", "Chạm vào tên dự án cần kiểm (hoặc Tất cả dự án) để mở danh sách thẻ."),
        ("Đi theo tuyến kệ: ", "Danh sách tự đưa thẻ Chưa có vị trí lên đầu, các thẻ còn lại gom theo từng Dãy – Tầng (ví dụ: Dãy 04 · Tầng A)."),
        ("Thu gọn tầng: ", "Chạm vào thanh tiêu đề của một tầng để thu gọn lại cho gọn màn hình."),
        ("Tìm và lọc nhanh: ", "Dùng ô tìm kiếm hoặc các nút lọc cố định trên cùng (Đã gán, Chưa đếm, Đã đếm, Đếm lần 2, Thẻ trống).")
    ])
    add_img(doc, "4-4_danh-sach-the-tang_mobile.png", "Hình 3: Danh sách thẻ gom theo từng Dãy – Tầng trên điện thoại", width_in=2.85)

    add_h2(doc, "3.2. Nhập số đếm trên trang chi tiết thẻ")
    add_bullets(doc, [
        ("Bước 1 — Mở thẻ: ", "Quét mã QR hoặc chạm vào dòng thẻ trong danh sách. Ô Người sửa tự điền theo tài khoản đang đăng nhập."),
        ("Bước 2 — Kiểm tra vị trí và mã hàng: ", "Nhập hoặc chọn vị trí từ danh sách gợi ý của tồn kho. Nếu vị trí chưa có trong tồn kho, màn hình sẽ hiện cảnh báo."),
        ("Bước 3 — Nhập số thực tế: ", "Gõ trực tiếp số đếm, gõ phép tính (ví dụ: 25*4+10) hoặc bấm Tính theo thùng / lẻ để cộng tự động."),
        ("Bước 4 — Chụp ảnh (nếu cần): ", "Bấm Chụp / chọn ảnh để lưu hình thực tế. Chạm vào nút Xem ảnh để phóng to kiểm tra."),
        ("Bước 5 — Lưu kết quả: ", "Bấm Lưu (hoặc Lưu & Tiếp để tự chuyển sang thẻ kế tiếp) ở thanh cố định dưới đáy màn hình.")
    ])
    add_callout(
        doc,
        "Chế độ đếm mù bắt buộc",
        "Nhân viên không thấy số SUM và số chênh lệch để đảm bảo đếm khách quan. Với nhóm có từ 2 thẻ trở lên, màn hình cấp thẻ chỉ báo đã đếm đủ hay chưa đủ thẻ; chênh lệch được tính trên tổng nhóm."
    )
    add_img(doc, "4-5_chi-tiet-the_mobile.png", "Hình 4: Màn hình chi tiết thẻ với công cụ tính thùng/lẻ và thanh Lưu cố định", width_in=2.85)

    add_h2(doc, "3.3. Làm việc khi kho mất Wi-Fi / 4G")
    add_bullets(doc, [
        ("Lưu tạm trên máy: ", "Nếu mất mạng lúc bấm Lưu, thẻ được giữ trong hàng đợi offline (tối đa 50 thẻ) và hiện thông báo chờ đồng bộ ở đầu trang."),
        ("Tự gửi lại khi có sóng: ", "Khi có mạng, hệ thống tự đẩy dữ liệu lên Google Sheet. Có thể chạm vào thông báo chờ đồng bộ để kiểm tra hoặc xóa."),
        ("Xử lý xung đột: ", "Nếu có người khác đã sửa cùng thẻ trong lúc mất mạng, hệ thống giữ kín số của người kia đối với Nhân viên và báo để Giám sát xử lý.")
    ])
    add_img(doc, "4-6_hang-doi-offline_mobile.png", "Hình 5: Cửa sổ quản lý danh sách thẻ chờ đồng bộ khi mất mạng", width_in=2.85)

    add_h1(doc, "4. Đếm lần 2 và xử lý các tình huống ngoại lệ")
    add_bullets(doc, [
        ("Đếm lần 2 độc lập: ", "Khi thẻ lệch vượt max(2% × SUM, 1 đơn vị), thẻ chuyển sang mục Đếm lần 2. Người đếm lần 1 không được tự đếm lần 2; người đếm lần 2 không thấy số lần 1 và nhập số độc lập."),
        ("Lần 2 vẫn lệch: ", "Nếu kết quả lần 2 vẫn vượt ngưỡng, thẻ chuyển sang trạng thái Chờ Giám sát duyệt."),
        ("Hàng ngoài tồn kho (Ngoài invent): ", "Nếu đếm được hàng không có trong danh sách Invent, vẫn bấm Lưu bình thường; hệ thống tự gắn nhãn Ngoài invent để Giám sát đối soát riêng."),
        ("Đổi vị trí thẻ đã đếm: ", "Chạm một dòng trong mục Các vị trí khác rồi bấm Lưu. Hệ thống giữ nguyên SUM đã chốt, chỉ cập nhật tồn kho hiện tại và ghi lịch sử."),
        ("Đếm lại và Gỡ thẻ: ", "Nhân viên chỉ được Đếm lại thẻ do chính mình đếm. Giám sát được Đếm lại thẻ bất kỳ và Gỡ thẻ. Cả hai thao tác đều bắt buộc nhập lý do."),
        ("Thẻ hỏng hoặc mất: ", "Báo Giám sát hoặc Quản trị chạy chức năng In lại 1 thẻ (giữ nguyên mã thẻ cũ) và ghi nhận lý do vào lịch sử."),
        ("Kỳ kiểm kê đã khóa: ", "Khi Quản trị đã Khóa kỳ, mọi thao tác lưu trên web đều bị từ chối để bảo toàn số liệu chốt sổ.")
    ])

    add_h1(doc, "5. Bảng Tổng quan và duyệt lệch cho Giám sát")
    add_bullets(doc, [
        ("Mở Bảng Tổng quan: ", "Đăng nhập tài khoản Giám sát → bấm Mở Dashboard Tổng quan tại khối Trung tâm điều hành."),
        ("Lọc và làm mới: ", "Chọn lọc theo Tất cả dự án hoặc từng dự án cụ thể. Dữ liệu là số liệu thời gian thực (tự làm mới mỗi 60 giây) và có nút Làm mới ngay."),
        ("Xử lý chênh lệch: ", "Bấm trực tiếp vào ô Tổng thiếu / Tổng thừa hoặc ô kệ trên Bản đồ dãy kệ để nhảy thẳng tới danh sách thẻ cần kiểm tra."),
        ("Duyệt kết quả & Xuất Excel: ", "Duyệt chấp nhận số đếm lần 2, ghi lý do duyệt/điều chỉnh và bấm Xuất Excel danh sách lệch để tải file báo cáo.")
    ])
    add_img(doc, "4-3_trang-chu-giam-sat_mobile.png", "Hình 6: Trang chủ của Giám sát trên điện thoại", width_in=2.85)
    add_img(doc, "7-1_dashboard-tong-quan_desktop.png", "Hình 7: Bảng Tổng quan điều hành kiểm kê trên máy tính", width_in=6.0)
    add_img(doc, "7-2_dashboard-top-lech_excel.png", "Hình 8: Biểu đồ 14 ngày, năng suất người đếm, Top hàng lệch và nút Xuất Excel", width_in=6.0)

    add_h1(doc, "6. Quy chuẩn in và dán thẻ ngoài kho")
    add_bullets(doc, [
        ("Chuẩn link QR: ", "Mọi thẻ QR in ra đều dùng định dạng duy nhất ?p=<fileId>&j=<mã dự án>&t=<mã thẻ> (hệ thống vẫn đọc được các thẻ đã in trước đây)."),
        ("Thiết lập in chuẩn: ", "Nhấn Ctrl+P trên tab In_QR, chọn khổ A4 dọc (2 thẻ/trang) hoặc A5 ngang (1 thẻ/trang), tỷ lệ Vừa với chiều rộng, lề Thường."),
        ("Cách dán thẻ: ", "Dán phẳng ở vị trí dễ quét mã QR, tránh gấp nếp qua vùng ô vuông QR; bọc túi nilon trong nếu khu vực kho ẩm hoặc nhiều bụi.")
    ])

    add_h1(doc, "7. Bảng xử lý sự cố thường gặp")
    add_table(
        doc,
        ["Sự cố", "Nguyên nhân thường gặp", "Cách xử lý"],
        [
            ["Không quét được mã QR", "Tem bị rách, mờ, chói sáng hoặc trình duyệt chưa cấp quyền camera.", "Bật quyền Camera cho trình duyệt; hoặc mở danh sách thẻ gõ tay mã thẻ để nhập. Báo Giám sát in lại thẻ hỏng."],
            ["Quên mã PIN hoặc bị khóa", "Nhập sai mã PIN quá 5 lần liên tiếp (tự khóa 10 phút) hoặc quên PIN.", "Chờ đủ 10 phút rồi thử lại. Nếu quên PIN, liên hệ Quản trị để đặt lại PIN tạm 6 số."],
            ["Thẻ hỏng hoặc bị mất", "Thẻ giấy rách, bong keo hoặc thất lạc trong quá trình xếp hàng.", "Báo Giám sát/Quản trị dùng chức năng In lại 1 thẻ đúng mã cũ, không tự viết mã mới."],
            ["Web trắng màn hình hoặc không cập nhật", "Trình duyệt lưu tạm bản cũ hoặc mạng yếu khi tải trang.", "Tải lại trang (Ctrl+Shift+R trên máy tính; đóng hẳn tab mở lại trên điện thoại)."],
            ["Mất mạng khi đang đếm", "Khu vực kho khuất sóng Wi-Fi hoặc hết dung lượng 4G.", "Tiếp tục bấm Lưu để giữ vào hàng đợi offline (tối đa 50 thẻ). Ra vùng có sóng bấm nút chờ đồng bộ."],
            ["Hệ thống báo quá tải / hết hạn mức", "Quá nhiều người bấm lưu cùng lúc vượt hạn mức Google.", "Chờ 30–60 giây rồi bấm thử lại. Nếu lỗi kéo dài cả ngày, báo IT kiểm tra hạn mức Google Apps Script."],
            ["Không lưu được (báo Kỳ đã khóa)", "Quản trị đã khóa sổ kỳ kiểm kê hiện tại.", "Liên hệ Giám sát hoặc Quản trị xác nhận trước khi mở kỳ tiếp theo."]
        ]
    )

    out = BASE_DIR / "02_Huong_Dan_Van_Hanh.docx"
    doc.save(str(out))
    print("[OK]", out.name)


# =============================================================================
# TÀI LIỆU 3: PHỤ LỤC KỸ THUẬT (IT / QUẢN TRỊ)
# =============================================================================
def build_doc_03_it():
    doc = new_doc()
    add_title_block(
        doc,
        "Hệ thống Thẻ Kiểm Đếm QR — Phụ lục Kỹ thuật (IT / Quản trị)",
        "Tài liệu kiến trúc, cấu trúc bảng dữ liệu, bảo mật, triển khai, migrate, sao lưu và vận hành hạn mức."
    )

    add_h1(doc, "Mục lục")
    add_bullets(doc, [
        ("1. Kiến trúc hệ thống và bảng thuật ngữ", ""),
        ("2. Cấu trúc các sheet trong Google Sheet", ""),
        ("3. Cấp quyền Google lần đầu (chỉ dành cho Quản trị)", ""),
        ("4. Bảng tra nhanh toàn bộ menu Apps Script", ""),
        ("5. Bảo mật PIN, phân quyền API và đếm mù ở BE", ""),
        ("6. Quy trình triển khai, Migrate và Kế hoạch quay lui", ""),
        ("7. Sao lưu, khôi phục, lưu ảnh và hạn mức Google", "")
    ])

    add_h1(doc, "1. Kiến trúc hệ thống và bảng thuật ngữ")
    add_p(doc, "Hệ thống gồm 3 lớp: Web App tĩnh (ES Modules, SPA, Service Worker triển khai trên Netlify tại <URL_WEB>), Backend API (Google Apps Script doPost/doGet) và cơ sở dữ liệu Google Sheet (<LINK_SHEET>) + Google Drive.")
    add_img(doc, "9-1_so-do-luong-he-thong.png", "Hình 1: Sơ đồ kiến trúc và luồng dữ liệu FE → Apps Script API → Google Sheet & Drive", width_in=6.0)
    add_p(doc, "Bảng thuật ngữ nghiệp vụ thống nhất: xem Tài liệu 01 — Mục 2.")

    add_h1(doc, "2. Cấu trúc các sheet trong Google Sheet")
    add_table(
        doc,
        ["Tên sheet", "Loại", "Cấu trúc và vai trò"],
        [
            ["Cấu hình", "Hệ thống", "Khóa cấu hình | Giá trị | Mô tả. Lưu version (2.0.0), period_code, period_start, period_status (Mở/Đã khóa), cutoff_time, tol_pct (2), tol_abs (1), max_print (200), max_create (2000), qr_mode (drive_cache/external)."],
            ["Người dùng", "Hệ thống", "6 cột: Tên | Salt | PIN băm (SHA-256) | Vai trò (COUNTER/SUPERVISOR/ADMIN) | Trạng thái (Hoạt động/Ngừng) | Bắt buộc đổi PIN (Có/Không). Không lưu PIN chữ rõ."],
            ["Dự án", "Hệ thống", "Mã dự án | Tên hiển thị | Tên sheet tồn kho | Tên sheet Tags."],
            ["<Sheet tồn kho>", "Dữ liệu nguồn", "Location | Product Code | Product Desc | Sum of Avail Qty. Được kiểm tra lỗi theo dòng (validatePivot_) trước khi nhập."],
            ["Tags <MÃ DỰ ÁN>", "Dữ liệu thẻ", "29 cột: tag_id, location, item_code, item_name, packing, qty_system, qty_counted, variance, status, last_count_date, note, updated_by, updated_at, qty_invent, sum_locked_at, flag, loc_counted, project, grp_tags, grp_counted, grp_var, qty_count2, count2_by, photo_url, printed_at, out_of_invent, approval_status, approved_by, approval_reason."],
            ["History", "Nhật ký", "15 cột lưu bất biến mọi thao tác web và sửa tay (ghi 'Không xác định (sửa tay)' nếu không lấy được email)."],
            ["Đối soát", "Báo cáo", "Tổng hợp theo nhóm Dự án + Location + Product Code, gồm cảnh báo Ngoài invent và Invent đổi."],
            ["Tổng quan", "Ảnh chụp", "Ảnh chụp số liệu tổng hợp tại mốc thời gian bấm Làm mới (khác với Dashboard web là thời gian thực)."],
            ["Form QR / In_QR", "In ấn", "Mẫu phiếu DOD và bảng dàn trang in QR tối đa 200 thẻ/lần."]
        ]
    )

    add_h1(doc, "3. Cấp quyền Google lần đầu (chỉ dành cho Quản trị)")
    add_p(doc, "Chỉ tài khoản Quản trị mở trực tiếp Google Sheet và chạy lệnh menu lần đầu mới cần thực hiện 4 bước cấp quyền Google OAuth dưới đây. Nhân viên kho chỉ dùng web nên không cần thao tác này.")
    add_bullets(doc, [
        ("Bước 1: ", "Hộp thoại 'Phải uỷ quyền' hiện ra → bấm OK."),
        ("Bước 2: ", "Chọn tài khoản Google quản trị → bấm Tiếp tục."),
        ("Bước 3: ", "Ở màn hình 'Google chưa xác minh ứng dụng này' → bấm Nâng cao → chọn 'Truy cập ứng dụng (không an toàn)'."),
        ("Bước 4: ", "Tích chọn đầy đủ các quyền truy cập Sheet & Drive → bấm Tiếp tục.")
    ])
    add_two_imgs(
        doc,
        "6-0_uy-quyen-b1.png", "Hình 2: Bước 1 — Hộp thoại Phải uỷ quyền",
        "6-0_uy-quyen-b2.png", "Hình 3: Bước 2 — Chọn tài khoản Google"
    )
    add_two_imgs(
        doc,
        "6-0_uy-quyen-b3.png", "Hình 4: Bước 3 — Xác nhận tiếp tục ứng dụng nội bộ",
        "6-0_uy-quyen-b4.png", "Hình 5: Bước 4 — Cấp quyền truy cập Sheet và Drive"
    )

    add_h1(doc, "4. Bảng tra nhanh toàn bộ menu Apps Script")
    add_p(doc, "Menu tổng 'Thẻ kiểm đếm 📱' gồm 4 nút chính và 3 menu con (Dự án & thẻ: 4 nút; Kỳ kiểm kê: 3 nút; Bảo trì & Quản trị: 9 nút).")
    add_table(
        doc,
        ["Vị trí / Tên nút", "Hàm xử lý", "Chức năng & ràng buộc"],
        [
            ["🖨️ In mã QR...", "printQRMenu", "Tạo bản in trên In_QR (tối đa 200 thẻ/lần để tránh quá thời gian chạy 6 phút); hỏi xác nhận nếu cần tạo thêm thẻ trống (tối đa 2.000 thẻ/lần); đánh dấu cột Đã in."],
            ["🔁 In lại 1 thẻ hỏng / mất...", "reprintTagMenu", "In lại đúng 1 thẻ theo mã cũ và ghi lý do vào History."],
            ["📥 Cập nhật tồn kho từ sheet", "importFromPivot", "Kiểm tra lỗi từng dòng trước khi ghi (validatePivot_); cảnh báo nếu vượt mốc cut-off; không ghi đè SUM thẻ đã đếm."],
            ["📊 Làm mới Tổng quan + Đối soát", "refreshReportsMenu", "Tạo lại ảnh chụp sheet Tổng quan và bảng Đối soát theo nhóm."],
            ["Dự án & thẻ → ➕ Thêm dự án mới", "addProjectMenu", "Hộp thoại chọn sheet tồn kho từ danh sách tab thực có hoặc tạo mới."],
            ["Dự án & thẻ → 🔖 Tạo thêm thẻ trống...", "createTagsPrompt", "Tạo trước tối đa 2.000 thẻ trống/lần (nhẹ hơn in QR vì không phải sinh ảnh)."],
            ["Dự án & thẻ → 🔢 Đánh lại số thứ tự thẻ từ 1", "resetTagNumberMenu", "Chặn cứng chọn YES nếu có thẻ đã đếm, đã in hoặc đã có History."],
            ["Dự án & thẻ → 🔒 Chốt lại SUM cho thẻ đã đếm", "acceptInventMenu", "Cập nhật SUM = invent hiện tại cho các thẻ có cảnh báo đổi tồn kho."],
            ["Kỳ kiểm kê → ⏱️ Đặt mốc cắt tồn kho", "setCutoffMenu", "Ghi thời điểm hiện tại vào cutoff_time trên sheet Cấu hình."],
            ["Kỳ kiểm kê → 🔒 Khóa kỳ & Sao lưu", "lockPeriodMenu", "Khóa ghi toàn hệ thống và sao lưu bản copy Sheet vào thư mục Drive 'Kiểm đếm - Sao lưu'."],
            ["Kỳ kiểm kê → 🔄 Mở kỳ kiểm kê mới", "openNewPeriodMenu", "Sao lưu kỳ cũ vào Drive, đặt lại số đếm về trống (giữ nguyên mã thẻ QR), mở kỳ mới."],
            ["Bảo trì → 🛠️ Cài đặt / Làm mới giao diện", "setup", "Khởi tạo toàn bộ sheet hệ thống, định dạng, công thức và trigger sửa tay."],
            ["Bảo trì → 👤 Tạo / Chuẩn hóa sheet Người dùng", "createUsersSheetMenu", "Tạo bảng Người dùng trống chuẩn SHA-256 (tùy chọn sinh 1 ADMIN PIN ngẫu nhiên hiện 1 lần) hoặc migrate bảng cũ."],
            ["Bảo trì → ➕ Thêm / đặt lại PIN người dùng", "addUserMenu", "Cấp tài khoản mới hoặc đặt lại PIN 6 số ngẫu nhiên hiện 1 lần, bắt buộc đổi PIN lần đầu."],
            ["Bảo trì → 📦 Chạy Migrate dữ liệu an toàn", "migrateAllMenu", "Chạy lại an toàn (idempotent): tạo Cấu hình, băm PIN cũ, bổ sung cột mới cho các sheet Tags."],
            ["Bảo trì → 🔧 Sửa lỗi công thức (#ERROR!)", "fixFormulaMenu", "Tự dò lại dấu ngăn công thức (',' hoặc ';') theo locale của Sheet."],
            ["Bảo trì → 🔍 Kiểm tra hệ thống", "systemCheckMenu", "Kiểm tra nhanh toàn bộ sheet, History, dịch vụ QR và link Web App."],
            ["Bảo trì → ⚡ In mã QR (nhập nhanh)", "printQRQuickMenu", "Hộp thoại nhập nhanh cú pháp <DỰ ÁN> <từ>-<đến> [A5]."],
            ["Bảo trì → 📝 Bật ghi email người sửa tay", "installEditTriggerMenu", "Cài installable trigger onEditTags_ ghi lịch sử sửa tay."],
            ["Bảo trì → 📦 Chuyển thẻ từ sheet 'Tags' cũ", "migrateLegacyMenu", "Tách dữ liệu từ sheet 'Tags' cũ sang từng sheet 'Tags <DỰ ÁN>'."]
        ]
    )

    add_h1(doc, "5. Bảo mật PIN, phân quyền API và đếm mù ở BE")
    add_bullets(doc, [
        ("Xác thực bắt buộc ở mọi endpoint: ", "Trong doPost(e), chỉ 'login' và 'ping' là công khai. Mọi API đọc/ghi khác đều yêu cầu token hợp lệ (TTL 12 giờ, lưu trên CacheService + PropertiesService)."),
        ("Băm PIN SHA-256 + Salt: ", "Mỗi tài khoản có salt ngẫu nhiên 16 ký tự; chỉ lưu SHA-256(salt + ':' + pin). Nhập sai 5 lần khóa 10 phút theo cả thiết bị và tài khoản."),
        ("Ép buộc đếm mù tại BE: ", "Hàm clean_(t), lookupItem và codeLocations tự động xóa trắng qty_system, qty_invent, variance, status, flag, grp_var trước khi trả JSON cho vai trò COUNTER. Khi xung đột offline (conflict), BE cũng chỉ trả clean_(cur)."),
        ("Khóa đồng thời & toàn vẹn: ", "Mọi thao tác ghi dùng LockService.getScriptLock() (15s) và kiểm tra version (updated_at). Khuyến nghị chỉ chia sẻ quyền Editor Google Sheet cho Quản trị; bật bảo vệ các cột công thức trên sheet Tags.")
    ])

    add_h1(doc, "6. Quy trình triển khai, Migrate và Kế hoạch quay lui")
    add_h2(doc, "6.1. Triển khai từng bước")
    add_bullets(doc, [
        ("Bước 1 — Sao lưu trước khi nâng cấp: ", "Tạo bản sao toàn bộ file Google Sheet vào Google Drive trước khi dán mã mới."),
        ("Bước 2 — Cập nhật Backend: ", "Mở Tiện ích mở rộng → Apps Script, dán toàn bộ nội dung BE.txt → Lưu → Triển khai → Quản lý các bản triển khai → Chọn 'Phiên bản mới' → Triển khai."),
        ("Bước 3 — Chạy Migrate an toàn: ", "Tải lại Google Sheet → mở menu Bảo trì & Quản trị → bấm '📦 Chạy Migrate dữ liệu an toàn'. Hàm chạy lại nhiều lần không hỏng dữ liệu và thẻ QR đã in."),
        ("Bước 4 — Đẩy Frontend: ", "Push mã nguồn web tĩnh (index.html, index.css, js/, sw.js) lên Git để Netlify tự deploy.")
    ])
    add_h2(doc, "6.2. Kế hoạch quay lui (Rollback)")
    add_bullets(doc, [
        ("Quay lui Backend: ", "Trong Apps Script → Quản lý các bản triển khai → chọn lại số phiên bản triển khai liền trước rồi lưu."),
        ("Quay lui dữ liệu Sheet: ", "Khôi phục từ bản sao lưu Google Drive đã tạo ở Bước 1 (hoặc dùng Lịch sử phiên bản của Google Sheets)."),
        ("Quay lui Frontend: ", "Trên bảng điều khiển Netlify → mục Deploys → chọn bản deploy ổn định trước đó → bấm Publish deploy.")
    ])

    add_h1(doc, "7. Sao lưu, khôi phục, lưu ảnh và hạn mức Google")
    add_bullets(doc, [
        ("Nơi lưu ảnh đính kèm: ", "Ảnh nén tại trình duyệt (tối đa 1280px, JPEG 0.7) lưu vào thư mục Google Drive 'Kiểm đếm - Ảnh' (bật quyền xem theo link để Lightbox hiển thị). Sheet chỉ lưu URL."),
        ("Sinh và cache ảnh QR: ", "Chế độ mặc định qr_mode = drive_cache sinh ảnh QR 1 lần cho mỗi mã thẻ và lưu vào thư mục Drive 'Kiểm đếm - Ảnh QR' để tái sử dụng không cần gọi dịch vụ ngoài mỗi lần mở In_QR; hỗ trợ chế độ dự phòng external trong sheet Cấu hình."),
        ("Cache Dashboard & hạn mức Apps Script: ", "getDashboard cache 45 giây trên CacheService để nhiều Giám sát xem cùng lúc không nhân N lần đọc Sheet. Hạn mức Google Apps Script: 6 phút/lần chạy, 30 thực thi đồng thời, 20.000 lượt UrlFetch/ngày (tài khoản cá nhân) hoặc 100.000/ngày (Workspace)."),
        ("Sao lưu định kỳ: ", "Mỗi lần Khóa kỳ hoặc Mở kỳ mới, hệ thống tự tạo bản sao đầy đủ vào thư mục Drive 'Kiểm đếm - Sao lưu'.")
    ])

    out = BASE_DIR / "03_Phu_Luc_Ky_Thuat_IT.docx"
    doc.save(str(out))
    print("[OK]", out.name)


def main():
    build_doc_01_management()
    build_doc_02_operations()
    build_doc_03_it()


if __name__ == "__main__":
    main()
