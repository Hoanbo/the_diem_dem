"""
tools/build_docs_2_1_2.py — Sinh bộ 3 tài liệu Word (.docx) khớp 100% mã nguồn 2.1.2:
  1. docs/01_Tom_Tat_Cho_Quan_Ly.docx (≤ 3 trang)
  2. docs/02_Huong_Dan_Van_Hanh.docx
  3. docs/03_Phu_Luc_Ky_Thuat.docx
"""
import os
from docx import Document
from docx.shared import Pt, RGBColor, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCS_DIR = os.path.join(ROOT, "docs")
IMG_DIR = os.path.join(DOCS_DIR, "images_212")

APP_VERSION = "2.1.2"
UPDATED_DATE = "16/12/2026"

BLUE_DARK = RGBColor(0x1E, 0x3A, 0x8A)
BLUE_MID = RGBColor(0x0F, 0x4C, 0x81)
GRAY_MUTED = RGBColor(0x47, 0x55, 0x69)
TEXT_INK = RGBColor(0x1F, 0x29, 0x37)


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_margins(cell, top=65, bottom=65, left=95, right=95):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1"):
    tblPr = table._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    ))


def new_doc(compact=False):
    doc = Document()
    margin = Cm(1.5) if compact else Cm(1.9)
    for sec in doc.sections:
        sec.top_margin = margin
        sec.bottom_margin = margin
        sec.left_margin = margin
        sec.right_margin = margin
    st = doc.styles["Normal"]
    st.font.name = "Segoe UI"
    st.font.size = Pt(9.5 if compact else 10.2)
    st.font.color.rgb = TEXT_INK
    st.paragraph_format.line_spacing = 1.12 if compact else 1.16
    st.paragraph_format.space_after = Pt(3 if compact else 4.5)
    return doc


def add_cover_header(doc, title, subtitle, compact=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(title)
    r.bold = True
    r.font.name = "Segoe UI"
    r.font.size = Pt(16 if compact else 18)
    r.font.color.rgb = BLUE_DARK

    p2 = doc.add_paragraph()
    p2.paragraph_format.space_after = Pt(6)
    r2 = p2.add_run(subtitle)
    r2.font.name = "Segoe UI"
    r2.font.size = Pt(9.5 if compact else 10.5)
    r2.font.color.rgb = GRAY_MUTED

    add_table(
        doc,
        ["Phiên bản", "Ngày cập nhật", "Người phụ trách", "Liên hệ"],
        [[APP_VERSION, UPDATED_DATE, "<TÊN_PHỤ_TRÁCH>", "<LIÊN_HỆ>"]],
        [2.8, 3.2, 5.5, 5.5] if not compact else [2.8, 3.2, 6.0, 6.0],
        compact=compact,
    )


def add_toc(doc, items, compact=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Mục lục")
    r.bold = True
    r.font.name = "Segoe UI"
    r.font.size = Pt(10 if compact else 11)
    r.font.color.rgb = BLUE_DARK
    for it in items:
        pi = doc.add_paragraph(style="List Bullet")
        pi.paragraph_format.space_after = Pt(1 if compact else 2)
        ri = pi.add_run(it)
        ri.font.name = "Segoe UI"
        ri.font.size = Pt(9 if compact else 9.8)


def add_h1(doc, text, compact=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8 if compact else 12)
    p.paragraph_format.space_after = Pt(3 if compact else 5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Segoe UI"
    r.font.size = Pt(11.5 if compact else 13)
    r.font.color.rgb = BLUE_DARK
    p._p.get_or_add_pPr().append(
        parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="2563EB"/></w:pBdr>')
    )
    return p


def add_h2(doc, text, compact=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6 if compact else 9)
    p.paragraph_format.space_after = Pt(2 if compact else 3.5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Segoe UI"
    r.font.size = Pt(10.2 if compact else 11.2)
    r.font.color.rgb = BLUE_MID
    return p


def add_bullet(doc, lead, body, compact=False):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(1.8 if compact else 3)
    p.paragraph_format.line_spacing = 1.1 if compact else 1.15
    sz = Pt(9.2 if compact else 10)
    if lead:
        r1 = p.add_run(lead)
        r1.bold = True
        r1.font.name = "Segoe UI"
        r1.font.size = sz
    r2 = p.add_run(body)
    r2.font.name = "Segoe UI"
    r2.font.size = sz
    return p


def add_callout(doc, title, body, bg="EFF6FF", border="2563EB", title_rgb=(0x1E, 0x40, 0xAF), compact=False):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Cm(18.0 if compact else 17.2)
    set_cell_shading(cell, bg)
    set_cell_margins(cell, top=70 if compact else 95, bottom=70 if compact else 95, left=130, right=120)
    cell._tc.get_or_add_tcPr().append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="none"/><w:bottom w:val="none"/><w:right w:val="none"/>'
        f'<w:left w:val="single" w:sz="20" w:space="0" w:color="{border}"/>'
        f'</w:tcBorders>'
    ))
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r1 = p.add_run(title + "\n")
    r1.bold = True
    r1.font.name = "Segoe UI"
    r1.font.size = Pt(9.3 if compact else 10)
    r1.font.color.rgb = RGBColor(*title_rgb)
    r2 = p.add_run(body)
    r2.font.name = "Segoe UI"
    r2.font.size = Pt(9 if compact else 9.6)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(1 if compact else 2)


def add_table(doc, headers, rows, widths_cm, compact=False):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    hdr_row = tbl.rows[0]
    hdr_row._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    pad = 50 if compact else 70
    fs = Pt(8.6 if compact else 9.1)
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        cell.width = Cm(widths_cm[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "1E3A8A")
        set_cell_margins(cell, top=pad, bottom=pad, left=80, right=80)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Segoe UI"
        r.font.size = fs
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for ri, rdata in enumerate(rows):
        row = tbl.rows[ri + 1]
        row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        fill = "F8FAFC" if ri % 2 == 1 else "FFFFFF"
        for ci, val in enumerate(rdata):
            cell = row.cells[ci]
            cell.width = Cm(widths_cm[ci])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_shading(cell, fill)
            set_cell_margins(cell, top=pad, bottom=pad, left=80, right=80)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08 if compact else 1.12
            r = p.add_run(str(val))
            r.font.name = "Segoe UI"
            r.font.size = fs
            if ci == 0:
                r.bold = True
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2 if compact else 3)


def add_img_pair(doc, img1_name, cap1, img2_name, cap2):
    p1 = os.path.join(IMG_DIR, img1_name)
    p2 = os.path.join(IMG_DIR, img2_name)
    if not (os.path.exists(p1) and os.path.exists(p2)):
        return
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, (path, cap) in enumerate([(p1, cap1), (p2, cap2)]):
        c_img = tbl.cell(0, idx)
        c_img.width = Cm(8.5)
        pi = c_img.paragraphs[0]
        pi.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pi.paragraph_format.space_after = Pt(2)
        pi.add_run().add_picture(path, width=Cm(6.4))

        c_cap = tbl.cell(1, idx)
        c_cap.width = Cm(8.5)
        pc = c_cap.paragraphs[0]
        pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pc.paragraph_format.space_after = Pt(4)
        rc = pc.add_run(cap)
        rc.italic = True
        rc.font.name = "Segoe UI"
        rc.font.size = Pt(8.8)
        rc.font.color.rgb = GRAY_MUTED


def add_img_single(doc, img_name, cap, width_cm=15.5):
    path = os.path.join(IMG_DIR, img_name)
    if not os.path.exists(path):
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))

    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_after = Pt(6)
    rc = pc.add_run(cap)
    rc.italic = True
    rc.font.name = "Segoe UI"
    rc.font.size = Pt(9)
    rc.font.color.rgb = GRAY_MUTED


# ==============================================================================
# FILE 1: 01_Tom_Tat_Cho_Quan_Ly.docx (≤ 3 trang)
# ==============================================================================
def build_doc1():
    doc = new_doc(compact=True)
    add_cover_header(
        doc,
        "Hệ thống Thẻ Kiểm Đếm QR — Tóm tắt cho Quản lý",
        "Tài liệu tổng quan phục vụ điều hành, phân quyền và kiểm soát kết quả kiểm kê kho.",
        compact=True,
    )
    add_toc(doc, [
        "1. Mục đích và giá trị mang lại",
        "2. Quy trình kiểm kê chuẩn",
        "3. Ba vai trò và ma trận phân quyền",
        "4. Nguyên tắc đếm khách quan",
        "5. Chỉ số theo dõi trên Bảng Tổng quan",
        "6. Rủi ro, 5 điều kiện vận hành bắt buộc và đầu mối hỗ trợ",
    ], compact=True)

    add_h1(doc, "1. Mục đích và giá trị mang lại", compact=True)
    p = doc.add_paragraph(
        "Hệ thống Thẻ Kiểm Đếm QR kết nối phiếu kiểm kê dán tại pallet với ứng dụng điện thoại (<LINK_WEB>) và sổ dữ liệu tổng hợp (<LINK_SHEET>). "
        "Nhân viên dùng điện thoại quét mã QR trên thẻ giấy để kiểm tra thông tin hàng hóa và nhập số lượng đếm trực tiếp thay vì nhập tay nhiều lần qua file rời. "
        "Hệ thống tự động áp dụng đếm mù cho nhân viên, tổng hợp chênh lệch theo nhóm hàng–vị trí, yêu cầu đếm lần 2 độc lập khi lệch vượt ngưỡng và lưu vết đầy đủ lịch sử từng thao tác. "
        "Quản lý theo dõi tiến độ toàn kho theo thời gian thực trên Bảng Tổng quan và xuất báo cáo Excel ngay khi cần."
    )
    p.paragraph_format.space_after = Pt(3)

    add_h1(doc, "2. Quy trình kiểm kê chuẩn", compact=True)
    steps = [
        ("Bước 1 — Chuẩn bị kỳ: ", "Quản trị tạo kỳ kiểm kê, đặt mốc cắt tồn kho, nạp bảng tồn kho và cấp tài khoản (Tên + mã PIN) cho nhân sự."),
        ("Bước 2 — In và dán thẻ giấy: ", "Giám sát hoặc Quản trị in phiếu QR (khổ A4 hoặc A5) và dán lên từng pallet, thùng hoặc vị trí kệ."),
        ("Bước 3 — Kiểm tra và đếm lần 1: ", "Nhân viên đối chiếu thẻ giấy chuẩn tại hiện trường, quét mã QR để kiểm tra thông tin, nhập số thực tế (đếm mù) và chụp ảnh đối chứng khi cần."),
        ("Bước 4 — Đếm lần 2 độc lập: ", "Nhóm hàng có tổng chênh lệch vượt ngưỡng tự động chuyển sang chờ người thứ hai đếm lại độc lập."),
        ("Bước 5 — Đối soát và duyệt lệch: ", "Giám sát xem Bảng Tổng quan, duyệt kết quả đếm lần 2, duyệt hoặc điều chỉnh chênh lệch kèm lý do và xuất báo cáo Excel."),
        ("Bước 6 — Khóa kỳ và lưu trữ: ", "Quản trị khóa kỳ kiểm kê để ngừng mọi chỉnh sửa và tự động tạo bản sao lưu toàn bộ sổ dữ liệu trên Google Drive."),
    ]
    for lead, body in steps:
        add_bullet(doc, lead, body, compact=True)

    add_h1(doc, "3. Ba vai trò và ma trận phân quyền", compact=True)
    p3 = doc.add_paragraph("Mọi thao tác ghi đều yêu cầu đăng nhập bằng Tên tài khoản và mã PIN (tối thiểu 6 chữ số). Người chưa đăng nhập chỉ được xem thông tin cơ bản của thẻ ở chế độ chỉ xem, không thấy số tồn kho hệ thống.")
    p3.paragraph_format.space_after = Pt(2)
    add_table(
        doc,
        ["Nhóm chức năng", "Nhân viên", "Giám sát", "Quản trị"],
        [
            ["Xem thẻ, nhập số đếm, lưu và chụp ảnh đối chứng", "Có", "Có", "Có"],
            ["Đếm lại thẻ do chính mình đếm lần 1 (có lý do, giới hạn 1 lần/vòng)", "Có", "Có", "Có"],
            ["Đếm lần 2 độc lập cho thẻ người khác đếm lần 1", "Có", "Có", "Có"],
            ["Xem số tồn kho hệ thống (SUM), chênh lệch và Bảng Tổng quan", "Không", "Có", "Có"],
            ["Duyệt đếm lần 2, duyệt hoặc điều chỉnh chênh lệch (kèm lý do)", "Không", "Có", "Có"],
            ["Xuất báo cáo Excel danh sách lệch, Gỡ thẻ, Đếm lại thẻ bất kỳ", "Không", "Có", "Có"],
            ["In mã QR và in lại thẻ hỏng / mất", "Không", "Có", "Có"],
            ["Quản lý người dùng, cấp/đặt lại PIN, ẩn và bảo vệ bảng Người dùng", "Không", "Không", "Có"],
            ["Nhập tồn kho, Chốt lại SUM, Thêm dự án, Tạo thêm thẻ, Đánh lại số thẻ", "Không", "Không", "Có"],
            ["Đặt mốc cắt tồn kho, Khóa kỳ kiểm kê, Mở kỳ kiểm kê, Bảo trì hệ thống", "Không", "Không", "Có"],
        ],
        [9.6, 2.8, 2.8, 2.8],
        compact=True,
    )

    add_h1(doc, "4. Nguyên tắc đếm khách quan", compact=True)
    add_bullet(doc, "Đếm mù bắt buộc: ", "Nhân viên không thấy tồn kho hệ thống, chênh lệch, trạng thái duyệt hay số đếm của người khác; mỗi nhân viên chỉ ghi nhận một lần mỗi vòng để tránh dò ngưỡng (chi tiết xem Tài liệu 02 — Phần A).", compact=True)
    add_bullet(doc, "Đếm lần 2 theo nhóm: ", "Chênh lệch được tính trên tổng cả nhóm (cùng dự án, vị trí chuẩn hóa và mã hàng). Khi tổng nhóm lệch vượt ngưỡng (mặc định lớn hơn 2% tồn kho hoặc 1 đơn vị), mọi thẻ trong nhóm phải được người khác đếm lại độc lập.", compact=True)
    add_bullet(doc, "Duyệt minh bạch: ", "Nhóm đếm lần 2 về trong ngưỡng được hệ thống tự duyệt; nếu vẫn lệch, Giám sát duyệt hoặc nhập số điều chỉnh kèm lý do bắt buộc. Mọi thay đổi số/mã/vị trí trên thẻ đã duyệt đều tự hủy duyệt cả nhóm để kiểm tra lại.", compact=True)

    add_h1(doc, "5. Chỉ số theo dõi trên Bảng Tổng quan", compact=True)
    add_bullet(doc, "Tiến độ thẻ và Bản đồ dãy kệ: ", "Số thẻ đã đếm trên tổng thẻ đã gán, tỷ lệ hoàn thành từng dự án và từng Dãy–Tầng (lọc nhanh khu vực chưa xong).", compact=True)
    add_bullet(doc, "Tỷ lệ khớp nhóm: ", "Tỷ lệ nhóm khớp hoàn toàn cộng nhóm lệch trong ngưỡng đã tự duyệt trên tổng nhóm đã chốt.", compact=True)
    add_bullet(doc, "Tổng thừa (+) / Tổng thiếu (−): ", "Tổng chênh lệch theo quy ước Thực tế − SUM, bấm trực tiếp để lọc Top nhóm lệch lớn nhất và xuất Excel.", compact=True)
    add_bullet(doc, "Cần xử lý và Cảnh báo: ", "Số thẻ chờ đếm lần 2, số thẻ chờ Giám sát duyệt, thẻ bị đổi tồn kho sau khi kiểm, thẻ ngoài tồn kho và cảnh báo trùng mã thẻ.", compact=True)

    add_h1(doc, "6. Rủi ro, 5 điều kiện vận hành bắt buộc và đầu mối hỗ trợ", compact=True)
    add_bullet(doc, "Giới hạn cần lưu ý: ", "Google Sheet cho phép mọi tài khoản có quyền Chỉnh sửa file can thiệp trực tiếp vào ô dữ liệu; bản sao lưu tạo file mới có mã file khác nên mã QR đã in vẫn trỏ về file gốc; giới hạn in tối đa 200 thẻ/lần để đảm bảo tốc độ xử lý của Google.", compact=True)
    add_callout(
        doc,
        "5 điều kiện vận hành bắt buộc",
        "1. Chỉ chia sẻ quyền Chỉnh sửa file Google Sheet cho Quản trị; Nhân viên và Giám sát thao tác qua trang web.\n"
        "2. Mọi tài khoản bắt buộc đổi sang mã PIN mạnh (tối thiểu 6 chữ số) ở lần đăng nhập đầu tiên.\n"
        "3. Luôn sao lưu trước khi khóa kỳ, mở kỳ kiểm kê hoặc nâng cấp sổ dữ liệu.\n"
        "4. Không xóa bộ nhớ khóa bảo mật hệ thống khi đang vận hành (mất khóa bảo mật phải cấp lại PIN cho toàn bộ tài khoản).\n"
        "5. Không đổi mã dự án và không đánh lại số thẻ sau khi đã in và dán phiếu QR ngoài kho.",
        bg="FFFBEB", border="D97706", title_rgb=(0x92, 0x40, 0x0E), compact=True,
    )
    p_end = doc.add_paragraph("Đầu mối hỗ trợ vận hành và kỹ thuật: <TÊN_PHỤ_TRÁCH> — Liên hệ: <LIÊN_HỆ>.")
    p_end.paragraph_format.space_after = Pt(0)

    out = os.path.join(DOCS_DIR, "01_Tom_Tat_Cho_Quan_Ly.docx")
    doc.save(out)
    print("WROTE:", out)


# ==============================================================================
# FILE 2: 02_Huong_Dan_Van_Hanh.docx
# ==============================================================================
def build_doc2():
    doc = new_doc(compact=False)
    add_cover_header(
        doc,
        "Hệ thống Thẻ Kiểm Đếm QR — Hướng dẫn Vận hành",
        "Tài liệu thao tác từng bước cho Nhân viên kiểm kê, Giám sát và Quản trị trên Google Sheet.",
        compact=False,
    )
    p_links = doc.add_paragraph("Địa chỉ trang web kiểm kê: <LINK_WEB>   |   Sổ dữ liệu Google Sheet (chỉ dành cho Quản trị): <LINK_SHEET>")
    p_links.runs[0].font.size = Pt(9.5)
    p_links.runs[0].font.color.rgb = GRAY_MUTED

    add_toc(doc, [
        "1. Bảng thuật ngữ thống nhất và quy trình tổng quan",
        "2. Phần A — Hướng dẫn cho Nhân viên kiểm kê",
        "3. Phần B — Hướng dẫn cho Giám sát",
        "4. Phần C — Hướng dẫn cho Quản trị trên Google Sheet",
        "5. Quy chuẩn thẻ giấy và đối chiếu ngoài kho",
        "6. Quy trình kiểm kê liên tục từ đầu đến cuối",
        "7. Bảng xử lý sự cố thường gặp",
    ])

    add_h1(doc, "1. Bảng thuật ngữ thống nhất và quy trình tổng quan")
    add_table(
        doc,
        ["Thuật ngữ", "Ý nghĩa thống nhất"],
        [
            ["Thẻ (Mã thẻ)", "Phiếu kiểm kê dán trên pallet, thùng hoặc vị trí kệ; mang mã định danh duy nhất (VD: KHO1-00001) và mã QR."],
            ["Tồn kho (Invent)", "Số lượng tồn kho theo sổ sách được nạp từ bảng tồn kho của từng dự án."],
            ["SUM", "Số lượng tồn kho hệ thống được đóng băng tại thời điểm đếm để làm mốc so sánh chênh lệch."],
            ["Thực tế", "Số lượng hàng thực tế nhân viên đếm được ngoài kho và nhập lên web."],
            ["Chênh lệch", "Tính theo công thức: Thực tế − SUM. Số dương (+) là Thừa, số âm (−) là Thiếu."],
            ["Nhóm", "Tập hợp các thẻ có cùng Dự án, cùng Vị trí chuẩn hóa và cùng Mã hàng. Chênh lệch luôn so sánh theo tổng nhóm."],
            ["Đếm mù", "Chế độ ẩn hoàn toàn SUM, chênh lệch và số của người khác đối với Nhân viên để đảm bảo đếm khách quan."],
            ["Đếm lần 2", "Vòng đếm độc lập bắt buộc do người khác thực hiện khi tổng chênh lệch của nhóm vượt ngưỡng cho phép."],
            ["Duyệt / Điều chỉnh", "Thao tác của Giám sát xác nhận chấp nhận kết quả đếm (Đã duyệt) hoặc chốt số lượng điều chỉnh cuối cùng (Điều chỉnh)."],
            ["Ngoài invent / Sai vị trí", "Cảnh báo hàng đếm được không có trong bảng tồn kho (Ngoài invent) hoặc có mã nhưng nằm ở vị trí khác (Sai vị trí)."],
            ["Kỳ kiểm kê", "Một đợt kiểm kê hoàn chỉnh có mã kỳ, ngày bắt đầu, mốc cắt tồn kho và trạng thái Mở hoặc Đã khóa."],
        ],
        [4.2, 13.0],
    )
    add_callout(
        doc,
        "Luồng vận hành tổng quan",
        "Chuẩn bị kỳ & nạp tồn kho (Quản trị) → In & dán thẻ giấy QR (Giám sát/Quản trị) → Đối chiếu thẻ giấy chuẩn, quét QR kiểm tra & đếm lần 1 (Nhân viên) → Đếm lần 2 độc lập nếu lệch vượt ngưỡng (Nhân viên khác) → Xem Tổng quan, duyệt lệch & xuất Excel (Giám sát) → Khóa kỳ & sao lưu Drive (Quản trị).",
    )

    # --- PHẦN A ---
    add_h1(doc, "2. Phần A — Hướng dẫn cho Nhân viên kiểm kê")

    add_h2(doc, "2.1. Chế độ chỉ xem, Đăng nhập và Đổi mã PIN lần đầu")
    add_bullet(doc, "Chế độ chỉ xem khi chưa đăng nhập: ", "Khi mở <LINK_WEB> hoặc quét QR mà chưa đăng nhập, màn hình hiện trạng thái 'Chưa đăng nhập (chỉ xem)'. Bạn vẫn xem được danh sách dự án, thông tin sản phẩm và các vị trí khác của mã hàng nhưng không thể chỉnh sửa hay lưu.")
    add_bullet(doc, "Đăng nhập bằng Tên và mã PIN: ", "Bấm nút '🔑 Đăng nhập' ở góc trên bên phải → nhập đúng Tên tài khoản và mã PIN được cấp → bấm 'Đăng nhập'.")
    add_bullet(doc, "Bắt buộc đổi PIN lần đầu: ", "Ở lần đăng nhập đầu tiên (hoặc sau khi được đặt lại PIN), hệ thống tự mở hộp thoại đổi PIN. Nhập PIN cũ và PIN mới tối thiểu 6 chữ số (không dùng dãy liên tiếp, số lặp một chữ số hoặc ngày sinh dạng ngày-tháng-năm) → bấm 'Xác nhận'.")
    add_bullet(doc, "Tự động đăng xuất: ", "Nếu không thao tác liên tục trong 30 phút, hệ thống tự đăng xuất để bảo vệ tài khoản.")
    add_img_pair(doc, "01_dang_nhap_mobile.png", "Hình 1: Màn hình đăng nhập bằng Tên tài khoản và mã PIN", "02_doi_pin_mobile.png", "Hình 2: Hộp thoại bắt buộc đổi mã PIN 6 chữ số")
    add_img_pair(doc, "03_trang_chu_chi_xem_mobile.png", "Hình 3: Trang chủ ở chế độ chỉ xem (chưa đăng nhập)", "04_trang_chu_nhan_vien_mobile.png", "Hình 4: Trang chủ của Nhân viên kiểm kê sau khi đăng nhập")

    add_h2(doc, "2.2. Quét mã QR và tìm thẻ theo tuyến kệ")
    add_bullet(doc, "Quét trực tiếp từ thẻ giấy: ", "Mở camera điện thoại hoặc bấm nút 'Quét thẻ' trên web → đưa vào mã QR trên phiếu giấy → màn hình Chi tiết thẻ mở ngay.")
    add_bullet(doc, "Chọn theo danh sách tuyến kệ: ", "Chạm vào dự án → chọn sắp xếp 'Sắp theo vị trí (đi theo tuyến)'. Nhóm 'Chưa có vị trí' hiện trên đầu, tiếp theo là từng nhóm Dãy · Tầng. Chạm vào tiêu đề từng tầng để thu gọn hoặc mở rộng.")
    add_bullet(doc, "Tìm kiếm và lọc nhanh: ", "Gõ mã thẻ, vị trí hoặc mã hàng vào ô tìm kiếm bám đỉnh; dùng dải nút lọc (Đã gán, Chưa đếm, Đã đếm, Đếm lần 2, Thẻ trống, Tất cả).")

    add_h2(doc, "2.3. Nhập số liệu, tính thùng/lẻ, chụp ảnh và Lưu")
    add_bullet(doc, "Kiểm tra thông tin thẻ: ", "Đối chiếu Vị trí, Mã sản phẩm, Tên sản phẩm và Quy cách trên màn hình với phiếu giấy chuẩn tại pallet. Nếu cần tra tên hàng theo mã, bấm nút 'Tra'.")
    add_bullet(doc, "Nhập số lượng thực tế: ", "Gõ trực tiếp số đếm được, nhập phép tính nhanh (VD: 25*4+10), hoặc mở mục 'Tính theo thùng / lẻ' để hệ thống tự nhân theo quy cách.")
    add_bullet(doc, "Ghi chú và chụp ảnh đối chứng: ", "Mở mục 'Ngày kiểm, Ghi chú & Ảnh' để điền ghi chú hoặc bấm chụp ảnh trực tiếp (ảnh tự nén gọn trước khi tải lên).")
    add_bullet(doc, "Lưu và chuyển thẻ kế tiếp: ", "Bấm 'Lưu' ở thanh cố định dưới đáy màn hình. Bấm 'Lưu & Tiếp ›' (hoặc bật ô 'Đếm nhanh') để lưu xong tự động chuyển sang thẻ chưa đếm kế tiếp. Hệ thống phản hồi ngắn gọn 'Đã ghi nhận'.")
    add_img_pair(doc, "05_danh_sach_the_mobile.png", "Hình 5: Danh sách thẻ gom nhóm theo Dãy · Tầng trên điện thoại", "06_chi_tiet_the_nv_mobile.png", "Hình 6: Màn hình Chi tiết thẻ của Nhân viên (đếm mù, thanh Lưu cố định)")

    add_h2(doc, "2.4. Đếm lần 2 độc lập")
    add_bullet(doc, "Khi nào cần đếm lần 2: ", "Khi nhóm hàng có tổng chênh lệch vượt ngưỡng, thẻ sẽ hiện nhãn 'Đếm lần 2' đối với những nhân viên không phải người đếm lần 1.")
    add_bullet(doc, "Cách thực hiện: ", "Mở thẻ → không thấy số lần 1 để đảm bảo khách quan → nhập số bạn đếm được vào ô 'Số đếm lần 2' → bấm 'Lưu lần 2'. Mỗi nhân viên chỉ được ghi nhận 1 lần cho mỗi thẻ trong vòng đếm lần 2.")

    add_h2(doc, "2.5. Làm việc khi mất mạng và xử lý xung đột")
    add_bullet(doc, "Lưu tạm trên điện thoại: ", "Khi kho mất sóng Wi-Fi/4G, bấm Lưu sẽ giữ thẻ trong hàng đợi chờ đồng bộ trên máy (tối đa 50 thẻ) và hiện thông báo số thẻ đang chờ ở đầu trang.")
    add_bullet(doc, "Tự gửi lại theo đúng tài khoản: ", "Mỗi thẻ chờ gắn với đúng tên người đếm. Khi có sóng, hệ thống tự đẩy lên các thẻ của chính bạn; nếu máy có thẻ chờ của người khác, hệ thống giữ nguyên và hiện rõ tên người đó.")
    add_bullet(doc, "Không đăng xuất khi còn thẻ chờ: ", "Nếu vẫn còn thẻ chưa gửi lên, không đăng xuất hay xóa dữ liệu trình duyệt cho tới khi đồng bộ xong. Chạm vào thông báo chờ đồng bộ để xem chi tiết, thử gửi lại hoặc xóa từng thẻ.")
    add_bullet(doc, "Khi hệ thống báo xung đột: ", "Nghĩa là trong lúc bạn mất mạng đã có người khác cập nhật cùng thẻ đó. Hệ thống giữ kín số của người kia và báo để bạn liên hệ Giám sát kiểm tra.")
    add_img_single(doc, "07_hang_doi_offline_mobile.png", "Hình 7: Cửa sổ quản lý hàng đợi thẻ chờ đồng bộ khi mất mạng", width_cm=7.0)

    add_h2(doc, "2.6. Những điều Nhân viên không được làm")
    add_bullet(doc, "Không tự đếm lần 2 thẻ của chính mình: ", "Hệ thống tự chặn nếu cùng một người đếm cả lần 1 và lần 2.")
    add_bullet(doc, "Không sửa số nhiều lần trên cùng thẻ: ", "Mỗi nhân viên chỉ được sửa (Đếm lại) thẻ của chính mình tối đa 1 lần trong vòng đếm và bắt buộc nhập lý do.")
    add_bullet(doc, "Không đổi mã hàng hoặc vị trí trên thẻ đã đếm khi thiếu lý do: ", "Hệ thống coi việc đổi mã hàng hoặc vị trí trên thẻ đã có số là Đếm lại, bắt buộc nhập lý do và chỉ cho người đếm lần 1 hoặc Giám sát thực hiện.")
    add_bullet(doc, "Không Gỡ thẻ và không xem Bảng Tổng quan: ", "Các thao tác này chỉ dành cho Giám sát và Quản trị.")

    # --- PHẦN B ---
    add_h1(doc, "3. Phần B — Hướng dẫn cho Giám sát")
    add_bullet(doc, "Trung tâm điều hành: ", "Sau khi đăng nhập tài khoản Giám sát, Trang chủ có thêm khối Trung tâm điều hành với 3 lối tắt: Mở Dashboard Tổng quan, Cần đếm lần 2 và Danh sách lệch.")
    add_bullet(doc, "Xem đầy đủ số liệu trên thẻ: ", "Khi mở bất kỳ thẻ nào, Giám sát thấy đủ SUM hệ thống, tồn kho hiện tại, chênh lệch, trạng thái nhóm (Chờ đếm lần 2, Chờ Giám sát duyệt, Đã duyệt, Điều chỉnh) và lịch sử đầy đủ.")
    add_bullet(doc, "Duyệt đếm lần 2: ", "Khi nhóm ở trạng thái 'Chờ Giám sát duyệt', bấm 'Chấp nhận lần 2' (có thể ghi lý do) để chốt số lần 2 làm kết quả chính thức cho cả nhóm.")
    add_bullet(doc, "Duyệt hoặc Điều chỉnh chênh lệch: ", "Trong khung 'Duyệt chênh lệch & In lại thẻ', chọn 'Đã duyệt' (chấp nhận số hiện tại) hoặc 'Điều chỉnh' (bắt buộc nhập thêm Số lượng điều chỉnh) và nhập lý do bắt buộc → bấm 'Lưu duyệt'.")
    add_bullet(doc, "Gỡ thẻ, Đếm lại và In lại thẻ: ", "Giám sát được Đếm lại thẻ bất kỳ, Gỡ thẻ (xóa hàng khỏi thẻ trống) và bấm 'In lại thẻ này' khi thẻ giấy bị rách/mất — tất cả đều bắt buộc nhập lý do và lưu vào lịch sử.")
    add_bullet(doc, "Theo dõi Bảng Tổng quan và Xuất Excel: ", "Mở Dashboard Tổng quan (số liệu thời gian thực, tự làm mới mỗi 60 giây, có nút 'Làm mới ngay'). Lọc theo từng dự án hoặc Tất cả dự án, bấm vào Tổng thiếu / Tổng thừa / Bản đồ dãy kệ để lọc nhanh, và bấm 'Xuất Excel danh sách lệch' để tải file báo cáo có kèm cột Trạng thái duyệt.")
    add_bullet(doc, "Xử lý cảnh báo 'Invent đổi sau khi kiểm': ", "Khi tồn kho trên sổ sách thay đổi sau thời điểm đã đếm, thẻ hiện biểu ngữ cảnh báo vàng. Giám sát kiểm tra chứng từ nhập–xuất rồi báo Quản trị chạy 'Chốt lại SUM' hoặc yêu cầu đếm lại.")
    add_img_pair(doc, "08_trang_chu_giam_sat_mobile.png", "Hình 8: Trang chủ của Giám sát với Trung tâm điều hành", "09_chi_tiet_the_gs_duyet_mobile.png", "Hình 9: Khung Đếm lần 2 và Duyệt / Điều chỉnh chênh lệch")
    add_img_single(doc, "10_dashboard_desktop.png", "Hình 10: Bảng Tổng quan điều hành kiểm kê trên máy tính", width_cm=16.5)

    # --- PHẦN C ---
    add_h1(doc, "4. Phần C — Hướng dẫn cho Quản trị trên Google Sheet")
    p_c = doc.add_paragraph("Các thao tác dưới đây thực hiện trực tiếp trong menu 'Thẻ kiểm đếm 📱' trên Google Sheet (<LINK_SHEET>). Menu luôn hiển thị đầy đủ ngay khi mở Sheet; khi bấm từng chức năng, hệ thống tự kiểm tra quyền theo tài khoản Google (Quản trị được chạy toàn bộ; Giám sát chỉ chạy được nhóm In QR và Làm mới báo cáo; Nhân viên không có quyền chạy lệnh trên Sheet).")
    p_c.paragraph_format.space_after = Pt(4)

    menu_guide = [
        ("Cấp quyền chạy lần đầu: ", "Khi Quản trị bấm lệnh đầu tiên trên file mới, Google yêu cầu xác nhận ủy quyền. Bấm OK → chọn tài khoản Google Quản trị → Nâng cao → Tiếp tục → Cho phép. Chỉ Quản trị cần làm bước này một lần."),
        ("🛠️ Cài đặt / Làm mới giao diện: ", "Dùng khi khởi tạo file lần đầu hoặc muốn định dạng lại các trang tính. Tạo đủ các bảng hệ thống, khởi tạo khóa bảo mật và đề nghị tạo tài khoản Quản trị đầu tiên."),
        ("👤 Tạo / Chuẩn hóa sheet Người dùng & 🙈 Ẩn và khóa bảo vệ sheet Người dùng: ", "Chuẩn hóa bảng tài khoản sang dạng bảo mật và ẩn + khóa bảo vệ tab Người dùng tránh sửa nhầm."),
        ("➕ Thêm / đặt lại PIN người dùng: ", "Dùng khi thêm nhân sự hoặc cấp lại PIN cho người quên. Nhập Tên, Vai trò (COUNTER / SUPERVISOR / ADMIN) và Email Google (nếu là Quản trị/Giám sát). Hệ thống sinh mã PIN tạm 6 số chỉ hiện 1 lần."),
        ("🔐 Đăng ký file vào ALLOWED_SHEETS: ", "Chạy một lần sau khi cài đặt để cấp phép cho trang web được phép truy cập vào file Google Sheet này."),
        ("📦 Chạy Migrate dữ liệu an toàn: ", "Chạy sau khi nâng cấp sổ dữ liệu để tự sao lưu Drive, đồng bộ cột, chuẩn hóa định dạng chống công thức lạ và đánh dấu thẻ đã in. Có thể chạy lại nhiều lần an toàn."),
        ("📥 Cập nhật tồn kho từ sheet: ", "Nạp số lượng tồn kho mới nhất vào các thẻ chưa đếm và cập nhật cột tồn kho hiện tại cho thẻ đã đếm. Trước khi ghi, hệ thống tự kiểm tra lỗi từng dòng (trùng vị trí+mã, sai số, trống ô) — dự án nào lỗi sẽ bỏ qua và báo rõ, các dự án hợp lệ vẫn nhập bình thường."),
        ("🖨️ In mã QR... / ⚡ In mã QR (nhập nhanh) / 🔁 In lại 1 thẻ hỏng / mất: ", "Tạo bản in trên tab In_QR theo khổ A4 dọc (2 thẻ/trang) hoặc A5 ngang (1 thẻ/trang). Tối đa 200 thẻ mỗi lần in. Nếu số thẻ cần in vượt số thẻ đang có, hệ thống hỏi xác nhận tạo thêm thẻ trống. Khi in lại 1 thẻ hỏng/mất, hệ thống giữ nguyên mã thẻ cũ và ghi lịch sử. Mẹo tốc độ: nếu cần in gấp hàng loạt đợt đầu (50–200 thẻ trong 2–3 giây), đổi cấu hình qr_mode sang external; khi muốn lưu ảnh QR cố định trên Drive thì giữ drive_cache."),
        ("➕ Thêm dự án mới & 🔖 Tạo thêm thẻ trống: ", "Khai báo thêm kho/dự án (chọn sheet tồn kho có sẵn hoặc tạo mới) và tạo thêm tối đa 2.000 thẻ trống mỗi lần."),
        ("🔒 Chốt lại SUM cho thẻ đã đếm: ", "Dùng khi có thẻ cảnh báo 'Invent đổi sau khi kiểm' và cần cập nhật lại SUM đã chốt theo tồn kho hiện tại cho toàn bộ thẻ cùng nhóm."),
        ("⏱️ Đặt mốc cắt tồn kho (Cut-off): ", "Ghi nhận mốc thời gian chốt tồn kho đầu kỳ; nếu ai nhập tồn kho sau mốc này, hệ thống sẽ hiện hộp thoại cảnh báo."),
        ("🔒 Khóa kỳ kiểm kê & Sao lưu: ", "Dùng khi kết thúc đợt kiểm kê. Hệ thống báo số thẻ chưa đếm/chờ lần 2/chờ duyệt, yêu cầu xác nhận 2 lần, khóa toàn bộ thao tác ghi và tự sao lưu file vào Drive."),
        ("🔄 Mở kỳ kiểm kê mới: ", "Sao lưu kỳ cũ vào Drive, xóa trắng số lượng đếm để bắt đầu kỳ tiếp theo nhưng giữ nguyên toàn bộ mã thẻ QR đã in."),
        ("🔍 Kiểm tra hệ thống / 🔧 Sửa lỗi công thức / 🧹 Dọn ảnh QR mồ côi / 📝 Bật ghi email sửa tay: ", "Các lệnh kiểm tra định kỳ giúp kiểm tra công thức lạ, dò lại dấu ngăn công thức, dọn ảnh QR không còn dùng trên Drive và bật ghi nhận khi có người sửa trực tiếp trên Sheet."),
    ]
    for lead, body in menu_guide:
        add_bullet(doc, lead, body)

    # --- PHẦN 5 ---
    add_h1(doc, "5. Quy chuẩn thẻ giấy và đối chiếu ngoài kho")
    add_callout(
        doc,
        "Nguyên tắc đối chiếu giữa Thẻ giấy và Web",
        "Thẻ giấy dán trực tiếp tại pallet/vị trí là dữ liệu chuẩn tại hiện trường. Trước khi đếm, nhân viên đối chiếu thông tin trên thẻ giấy, quét mã QR trên thẻ để kiểm tra thông tin hiển thị trên web, sau đó mới tiến hành đếm thực tế và nhập số liệu lên web.",
    )
    add_bullet(doc, "Thông tin in sẵn trên thẻ giấy: ", "Tên dự án, Mã thẻ duy nhất (VD: KHO1-00001) và ô mã QR chuẩn (?p=<fileId>&j=<mã dự án>&t=<mã thẻ>).")
    add_bullet(doc, "Thông tin viết tay trên thẻ giấy: ", "Tên hàng, Vị trí, Mã hàng, Trạng thái hàng, Quy cách, Số lượng đếm thực tế, Ngày kiểm và Chữ ký người kiểm.")
    add_bullet(doc, "Cách in và dán chuẩn: ", "Mở tab In_QR → nhấn Ctrl + P → chọn khổ A4 dọc (2 thẻ/trang) hoặc A5 ngang (1 thẻ/trang), tỷ lệ Vừa với chiều rộng, lề Thường. Dán thẻ phẳng nơi dễ thấy, không gấp nếp qua ô vuông QR; bọc túi nilon trong nếu khu vực ẩm hoặc bụi. Quét thử 1–2 thẻ trước khi dán hàng loạt.")

    # --- PHẦN 6 ---
    add_h1(doc, "6. Quy trình kiểm kê liên tục từ đầu đến cuối")
    full_proc = [
        "1. Quản trị mở kỳ kiểm kê mới (hoặc kiểm tra kỳ đang Mở), đặt mốc cắt tồn kho và chạy Cập nhật tồn kho từ sheet.",
        "2. Quản trị kiểm tra danh sách nhân sự trong bảng Người dùng, cấp PIN cho nhân viên mới và ngừng tài khoản nhân sự không tham gia.",
        "3. Giám sát hoặc Quản trị in phiếu QR theo từng dự án (tối đa 200 thẻ/lần), quét thử và bàn giao dán thẻ ngoài kho.",
        "4. Nhân viên dán thẻ giấy, ghi nhận thông tin chuẩn trên thẻ giấy tại từng pallet/vị trí.",
        "5. Nhân viên mở web (<LINK_WEB>), đăng nhập bằng Tên + PIN (đổi PIN 6 số ở lần đầu).",
        "6. Nhân viên quét mã QR trên thẻ giấy để kiểm tra thông tin sản phẩm và vị trí, sau đó tiến hành đếm thực tế, nhập số lượng (kèm ảnh đối chứng nếu cần) và bấm Lưu.",
        "7. Nếu kho mất sóng, nhân viên tiếp tục đếm bình thường (lưu tạm tối đa 50 thẻ trên máy) và giữ nguyên phiên đăng nhập cho tới khi có sóng để đồng bộ hết.",
        "8. Với các nhóm hàng lệch vượt ngưỡng, một nhân viên khác (không phải người đếm lần 1) vào mục Đếm lần 2 để đếm độc lập.",
        "9. Giám sát theo dõi Bảng Tổng quan, kiểm tra hàng Ngoài invent / Invent đổi, duyệt đếm lần 2, duyệt hoặc điều chỉnh chênh lệch (kèm lý do) và xuất báo cáo Excel.",
        "10. Quản trị chạy Kiểm tra hệ thống, sau đó bấm Khóa kỳ kiểm kê & Sao lưu để chốt sổ và lưu bản sao lên Google Drive.",
    ]
    for step in full_proc:
        p = doc.add_paragraph(step)
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.left_indent = Cm(0.4)

    # --- PHẦN 7 ---
    add_h1(doc, "7. Bảng xử lý sự cố thường gặp")
    add_table(
        doc,
        ["Hiện tượng / Thông báo trên màn hình", "Nguyên nhân", "Cách xử lý"],
        [
            ["Báo: 'Sai Tên tài khoản, mã PIN hoặc tài khoản đã ngừng hoạt động.'", "Gõ sai tên/PIN, tài khoản bị chuyển sang Ngừng hoặc nhập PIN chữ rõ trực tiếp vào Sheet.", "Kiểm tra lại đúng Tên và PIN; nếu quên hoặc chưa cấp qua menu, nhờ Quản trị chạy 'Thêm / đặt lại PIN người dùng'."],
            ["Báo: 'Tài khoản tạm khóa 10 phút do nhập sai quá 5 lần.'", "Nhập sai PIN liên tiếp 5 lần trên cùng tài khoản.", "Chờ đủ 10 phút rồi đăng nhập lại; nếu quên PIN thì báo Quản trị cấp lại."],
            ["Báo: 'Phiên đăng nhập không hợp lệ hoặc đã hết hạn.'", "Hết thời hạn phiên (mặc định 12 giờ), quá 30 phút không thao tác, hoặc tài khoản vừa đổi/đặt lại PIN.", "Bấm Đăng nhập lại bằng Tên và PIN hiện tại."],
            ["Báo: 'Bạn phải đổi mã PIN ở lần đăng nhập đầu tiên.'", "Đang dùng PIN tạm hoặc PIN chưa đủ 6 số / thuộc danh sách PIN yếu.", "Nhập PIN mới tối thiểu 6 chữ số không lặp, không liên tiếp, không trùng ngày sinh rồi bấm Xác nhận."],
            ["Báo: 'Kỳ kiểm kê đã khóa. Không thể ghi dữ liệu.'", "Quản trị đã khóa sổ kỳ kiểm kê hiện tại.", "Chỉ được xem số liệu; nếu cần mở lại hoặc chuyển kỳ, liên hệ Quản trị."],
            ["Báo: 'Hệ thống đang bận xử lý yêu cầu khác. Vui lòng thử lại sau vài giây.'", "Nhiều người bấm Lưu cùng một thời điểm.", "Web tự thử lại tối đa 2 lần; nếu vẫn báo, đợi 3–5 giây rồi bấm Lưu lại."],
            ["Báo xung đột ('Thẻ vừa có người khác cập nhật...')", "Có người khác đã lưu thẻ này trước khi bạn đồng bộ hoặc bấm Lưu.", "Nhân viên báo Giám sát kiểm tra; Giám sát xem lại số mới nhất rồi quyết định giữ hay ghi đè."],
            ["Báo: 'Bạn đã ghi nhận thẻ này rồi. Liên hệ Giám sát nếu cần điều chỉnh.'", "Nhân viên đã hoàn thành lượt ghi cho thẻ này trong vòng hiện tại.", "Liên hệ Giám sát nếu phát hiện đếm nhầm cần điều chỉnh."],
            ["Mất mạng, đầu trang hiện 'N thẻ chờ đồng bộ'", "Điện thoại mất Wi-Fi/4G khi bấm Lưu.", "Giữ nguyên đăng nhập, di chuyển ra vùng có sóng để web tự gửi lại; không xóa dữ liệu trình duyệt."],
            ["Báo: 'Kích thước ảnh không hợp lệ (tối đa 2MB)' hoặc 'chỉ chấp nhận JPEG'", "Ảnh gốc quá lớn hoặc sai định dạng.", "Chụp lại trực tiếp bằng camera trên điện thoại (web tự nén về chuẩn JPEG gọn nhẹ)."],
            ["Không quét được mã QR", "Chưa cấp quyền camera cho trình duyệt, thẻ bị mờ/gấp nếp hoặc thiếu ánh sáng.", "Cấp quyền camera trong cài đặt trình duyệt, lau ống kính; nếu thẻ rách/mờ thì báo Giám sát bấm 'In lại thẻ này' hoặc gõ mã thẻ vào ô tìm kiếm."],
            ["Báo: 'File dữ liệu không nằm trong danh sách được phép truy cập.'", "Mở link web không đúng mã file hoặc file chưa được đăng ký cho phép.", "Mở lại đúng link QR của kỳ hiện tại; Quản trị chạy menu 'Đăng ký file vào ALLOWED_SHEETS'."],
            ["Sheet hiện lỗi #ERROR! hoặc #PARSE!", "Khác dấu ngăn công thức (dấu phẩy / chấm phẩy) theo ngôn ngữ Google Sheet.", "Quản trị chạy menu 'Bảo trì & Quản trị → 🔧 Sửa lỗi công thức (#ERROR!)'."],
            ["Hộp thoại In QR không hiện trên Sheet", "Trình duyệt chặn cửa sổ bật lên hoặc tài khoản không có quyền Giám sát/Quản trị.", "Cho phép pop-up cho Google Sheets và kiểm tra email trong sheet Người dùng có vai trò tối thiểu SUPERVISOR."],
            ["Trang web chưa hiện giao diện bản cập nhật", "Trình duyệt còn giữ bộ nhớ đệm cũ.", "Đóng hẳn tab trình duyệt mở lại (hoặc nhấn Ctrl + F5 trên máy tính); web cũng tự xóa đệm và tải lại khi lệch phiên bản chính."],
        ],
        [5.2, 5.2, 6.8],
    )

    out = os.path.join(DOCS_DIR, "02_Huong_Dan_Van_Hanh.docx")
    doc.save(out)
    print("WROTE:", out)


# ==============================================================================
# FILE 3: 03_Phu_Luc_Ky_Thuat.docx
# ==============================================================================
def build_doc3():
    doc = new_doc(compact=False)
    add_cover_header(
        doc,
        "Hệ thống Thẻ Kiểm Đếm QR — Phụ lục Kỹ thuật (IT / Quản trị)",
        "Tài liệu kiến trúc, cấu trúc bảng dữ liệu, quy tắc nghiệp vụ, API, bảo mật, triển khai và khôi phục.",
        compact=False,
    )
    p_links = doc.add_paragraph("Web App: <LINK_WEB>   |   Google Sheet: <LINK_SHEET>   |   Mã nguồn BE: backend/Code.gs + backend/appsscript.json")
    p_links.runs[0].font.size = Pt(9.3)
    p_links.runs[0].font.color.rgb = GRAY_MUTED

    add_toc(doc, [
        "1. Kiến trúc hệ thống và luồng dữ liệu",
        "2. Cấu trúc các sheet và cột dữ liệu",
        "3. Quy tắc nghiệp vụ cốt lõi",
        "4. Bảng tham số cấu hình (sheet Cấu hình)",
        "5. Danh mục API doPost và phân quyền",
        "6. Cơ chế bảo mật (BE & FE)",
        "7. Hướng dẫn triển khai từng bước và kế hoạch quay lui",
        "8. Sao lưu và khôi phục (Disaster Recovery)",
        "9. Giới hạn, hạn mức và kiểm thử",
        "10. Lịch bảo trì vận hành",
    ])

    add_h1(doc, "1. Kiến trúc hệ thống và luồng dữ liệu")
    add_bullet(doc, "Frontend (PWA tĩnh trên Netlify): ", "HTML/CSS thuần kết hợp ES Modules (js/api.js, js/store.js, js/core.js, js/ui.js, js/app.js, js/views/*), tự lưu thư viện khóa phiên bản (js/vendor/xlsx.full.min.js v0.20.3, html5-qrcode.min.js v2.3.8), Service Worker (sw.js) chỉ precache tài nguyên tĩnh và không bao giờ cache API POST. Cấu hình js/config.js được sinh tự động lúc build bằng tools/gen-config.mjs từ biến môi trường API_URL.")
    add_bullet(doc, "Backend (Google Apps Script Web App): ", "Nguồn duy nhất tại backend/Code.gs kèm manifest backend/appsscript.json (timeZone: Asia/Ho_Chi_Minh, runtimeVersion: V8). Nhận mọi yêu cầu qua doPost(e) dạng JSON (Content-Type: text/plain để tránh preflight CORS); doGet() chỉ trả 'OK'.")
    add_bullet(doc, "Lưu trữ (Google Sheet & Google Drive): ", "Google Sheet lưu toàn bộ thẻ, tồn kho, lịch sử, người dùng, cấu hình, nhật ký bảo mật; Google Drive lưu ảnh chụp riêng tư (thư mục 'Kiểm đếm - Ảnh'), ảnh QR cache theo từng file ('Kiểm đếm - Ảnh QR - <sid8>') và bản sao lưu ('Kiểm đếm - Sao lưu').")
    add_bullet(doc, "Luồng xử lý chuẩn: ", "Trình duyệt gửi POST {fn, args, token, device, sheetId} → doPost kiểm tra ALLOWED_SHEETS, xác thực token HMAC+pv, kiểm tra quyền PERMISSIONS → đọc thẻ dự án tối đa 1 lần (TAGS_MEM_CACHE_) → xử lý & ghi an toàn qua setValuesSafe_ dưới LockService → trả JSON đã lọc theo vai trò.")

    add_h1(doc, "2. Cấu trúc các sheet và cột dữ liệu")
    add_table(
        doc,
        ["Tên sheet", "Vai trò & cấu trúc chính"],
        [
            ["Dự án", "4 cột: Mã dự án | Tên hiển thị | Tên sheet tồn kho | Tên sheet Tags."],
            ["Tags <MÃ_DỰ_ÁN>", "31 cột (TAG_KEYS): lưu toàn bộ dữ liệu kiểm đếm, công thức variance/status/flag, cột nhóm, đếm lần 2, duyệt và điều chỉnh."],
            ["<Sheet tồn kho>", "Bảng tồn kho gốc theo từng dự án (nhận diện linh hoạt cột Location, Product Code, Product Desc, Sum of Avail Qty qua parsePivotHeader_)."],
            ["History", "16 cột (HIST_HEADERS): Thời gian | Mã thẻ | Người thực hiện | Hành động | Trường thay đổi | Giá trị cũ | Giá trị mới | Vị trí | Mã hàng | Tên hàng | SUM | Thực tế | Chênh lệch | Trạng thái | Diễn giải | Kỳ."],
            ["Người dùng", "7 cột (USER_HEADERS): Tên | Salt (16 ký tự) | PIN băm (h2:HMAC-SHA256) | Vai trò (COUNTER/SUPERVISOR/ADMIN) | Trạng thái (Hoạt động/Ngừng) | Bắt buộc đổi PIN (Có/Không) | Email (tùy chọn)."],
            ["Cấu hình", "3 cột: Khóa cấu hình | Giá trị | Mô tả (16 khóa quản trị động)."],
            ["Nhật ký bảo mật", "5 cột: Thời gian | Sự kiện | Tài khoản / Nguồn | Thiết bị | Chi tiết (có throttle chống spam)."],
            ["Tổng quan & Đối soát", "Ảnh chụp báo cáo tổng hợp trên Sheet (có mốc thời gian chụp, bảng THEO DỰ ÁN, cột Trạng thái duyệt và nhóm tự duyệt trong ngưỡng)."],
            ["Form QR & In_QR", "Mẫu thẻ giấy (Form QR) và bảng xuất bản in hàng loạt A4/A5 (In_QR dùng công thức =IMAGE(...))."],
        ],
        [4.2, 13.0],
    )

    add_h2(doc, "2.1. Chi tiết 31 cột trong sheet Tags <MÃ_DỰ_ÁN> (TAG_KEYS)")
    add_table(
        doc,
        ["Khóa cột", "Tiêu đề (TAG_LABELS)", "Công dụng"],
        [
            ["tag_id, project, printed_at", "TAGS, Dự án, Đã in", "Định danh thẻ (khóa cảnh báo sửa), mã dự án, thời điểm in (chặn đánh lại số thẻ)."],
            ["location, item_code, item_name, packing", "Location, Product Code, Product Desc, UOM", "Thông tin vị trí, mã hàng, tên hàng và quy cách đóng gói."],
            ["qty_system, qty_invent, sum_locked_at, loc_counted", "SUM, SUM invent hiện tại, Chốt SUM lúc, Vị trí lúc đếm", "SUM đóng băng khi đếm, tồn kho hiện hành để phát hiện Invent đổi, mốc chốt và vị trí lúc đếm."],
            ["qty_counted, last_count_date, note, photo_url", "Thực Tế, Ngày kiểm kê, Ghi chú, Ảnh", "Số lượng đếm lần 1, ngày đếm, ghi chú và tham chiếu ảnh riêng tư dạng drive:<fileId>."],
            ["variance, status, flag", "Chênh lệch, Trạng thái, Cảnh báo", "3 cột công thức tự tính trên Sheet (bảo toàn khi ghi bằng phân đoạn không đụng cột công thức)."],
            ["grp_tags, grp_counted, grp_var", "Số thẻ cùng nhóm, Tổng đếm nhóm, Chênh lệch nhóm", "Giá trị tổng hợp cấp nhóm do code ghi trực tiếp theo normLoc_ (syncGroupValuesFromMem_)."],
            ["count1_by, qty_count2, count2_by", "Người đếm lần 1, Đếm lần 2, Người đếm lần 2", "Theo dõi độc lập người đếm lần 1 và kết quả/người đếm lần 2."],
            ["out_of_invent, approval_status, approved_by, approval_reason, adjusted_qty", "Ngoài invent, Trạng thái duyệt, Người duyệt, Lý do duyệt, Số lượng điều chỉnh", "Cờ ngoài tồn kho / sai vị trí, trạng thái duyệt, người duyệt, lý do và số điều chỉnh khi chọn Điều chỉnh."],
            ["updated_by, updated_at", "Người cập nhật, Cập nhật lúc", "Ghi nhận tài khoản từ phiên đăng nhập và dùng updated_at làm version chống ghi đè."],
        ],
        [4.8, 4.8, 7.6],
    )

    add_h1(doc, "3. Quy tắc nghiệp vụ cốt lõi (mô tả duy nhất tại đây)")
    add_bullet(doc, "Khóa nhóm và chuẩn hóa vị trí (normLoc_): ", "Khóa nhóm = Dự án + '|' + normLoc_(Vị trí) + '|' + Mã hàng. Hàm normLoc_ chuyển chữ hoa, chuẩn hóa dấu gạch (–, —, _, /), bỏ khoảng trắng thừa và bỏ tiền tố 'R' đứng trước chữ số (VD: 'r04 – a_01' → '04-A-01'; 'RACK/02' giữ nguyên 'RACK-02').")
    add_bullet(doc, "Quy ước chênh lệch và ngưỡng đếm lần 2: ", "Chênh lệch = Thực tế − SUM (+ là Thừa, − là Thiếu). Ngưỡng = max(tol_abs, |SUM| × tol_pct / 100). Chỉ tính khi đủ thẻ trong nhóm đã đếm (nếu chưa đủ → 'Chưa đủ thẻ').")
    add_bullet(doc, "Máy trạng thái nhóm (evaluateGroupPure_): ", "Chưa kiểm → Chưa đủ thẻ → (đủ thẻ & |lệch| ≤ ngưỡng: Đủ thẻ trong ngưỡng; |lệch| > ngưỡng: Chờ đếm lần 2 — yêu cầu MỌI thẻ trong nhóm có qty_count2 bởi người khác count1_by) → khi đủ lần 2 cả nhóm: tổng hiệu lực trong ngưỡng → Đã duyệt (tự động) (nhóm AUTO_OK, tính đạt vào Tỷ lệ khớp); ngoài ngưỡng → Chờ Giám sát duyệt → Đã duyệt hoặc Điều chỉnh (dùng adjusted_qty làm số hiệu lực).")
    add_bullet(doc, "Hủy duyệt toàn nhóm (resetGroupApprovalInMem_): ", "Khi bất kỳ thẻ nào đổi qty_counted, item_code, location hoặc bị GỠ THẺ, server tự xóa approval_status, approved_by, approval_reason, qty_count2, count2_by, adjusted_qty của mọi thẻ cùng nhóm và ghi History 'HỦY DUYỆT NHÓM'.")
    add_bullet(doc, "Phân loại hành động và count1_by: ", "Server tự phân loại qua classifySaveAction_: xóa item_code/location = GỠ THẺ (cần clear_tag + reason); đổi qty_counted/item_code/location trên thẻ đã đếm = ĐẾM LẠI (cần reason + đúng count1_by hoặc recount_any, không fallback updated_by). Đổi vị trí thẻ đã đếm giữ nguyên SUM đã chốt, chỉ cập nhật qty_invent.")
    add_bullet(doc, "Cờ Ngoài invent / Sai vị trí: ", "Chỉ gắn khi đọc được tồn kho thành công: mã không có ở bất kỳ vị trí nào → 'Ngoài invent'; có ở vị trí khác → 'Sai vị trí so với invent'.")
    add_bullet(doc, "Kỳ kiểm kê và khóa kỳ (isPeriodLocked_): ", "So sánh bằng norm_(period_status) === 'da khoa'. Khi khóa, API từ chối mọi thao tác ghi; onEditTags_ hoàn tác sửa 1 ô (oldValue undefined → clearContent) và ghi cảnh báo khi dán nhiều ô.")

    add_h1(doc, "4. Bảng tham số cấu hình (sheet Cấu hình)")
    add_table(
        doc,
        ["Khóa", "Mặc định", "Ý nghĩa kỹ thuật"],
        [
            ["version", APP_VERSION, "Phiên bản Backend (đồng bộ với APP_VERSION)."],
            ["period_code / period_start / period_status / cutoff_time", "KK-01 / (ngày) / Mở / (trống)", "Quản lý mã kỳ, ngày bắt đầu, trạng thái Mở/Đã khóa và mốc cắt tồn kho."],
            ["tol_pct / tol_abs", "2 / 1", "Ngưỡng % và ngưỡng tuyệt đối kích hoạt đếm lần 2 theo nhóm."],
            ["max_print / max_create", "200 / 2000", "Giới hạn số thẻ tối đa mỗi lần in QR và mỗi lần tạo thẻ trống."],
            ["max_qty / allow_decimal", "10000000 / Không", "Trần số lượng nhập và cờ cho phép số thập phân (tối đa 3 chữ số lẻ)."],
            ["pin_min_length / token_ttl_hours", "6 / 12", "Độ dài tối thiểu của PIN và thời hạn sống của token HMAC (giờ)."],
            ["dash_cache_sec", "45", "Thời gian cache getDashboard trên ScriptCache (giây), giới hạn kích thước < 98KB."],
            ["debug", "Không", "Ghi thời gian thực thi (ms) của getTag, saveTag, getTagListV2_ vào Logger."],
            ["qr_mode", "drive_cache", "drive_cache (lưu ảnh QR trên Drive theo lô 20, cấp quyền 1 lần ở cấp thư mục + ghi cột ảnh bằng 1 lệnh setValues) hoặc external (tạo trực tiếp =IMAGE(...) trong ~2–3 giây)."],
        ],
        [4.8, 3.6, 8.8],
    )

    add_h1(doc, "5. Danh mục API doPost và phân quyền")
    add_table(
        doc,
        ["Hàm (fn)", "Quyền yêu cầu", "Tham số & Phản hồi / Cờ lỗi chính"],
        [
            ["ping, login", "Công khai", "ping → {ok, app, version, period, periodStatus}; login(name, pin) → {token, name, role, permissions, mustChangePin, version, period, periodStatus}."],
            ["getProjectList, getTagList, getTag, codeLocations, getLocations", "Công khai (chỉ xem đếm mù) / Đăng nhập", "Khi chưa đăng nhập hoặc COUNTER: ẩn toàn bộ trường hệ thống & trạng thái nhóm. Khi SUPERVISOR/ADMIN: trả đầy đủ."],
            ["changePin", "Đã đăng nhập", "changePin(oldPin, newPin) → {ok, token (pv mới), permissions, mustChangePin:false}. Cờ mustChangePin chặn các fn khác khi chưa đổi."],
            ["lookupItem", "Đã đăng nhập", "Tra tên và vị trí theo mã. Khi đếm mù chỉ trả {found, name, others (ẩn qty)}."],
            ["saveTag", "save_tag (+ clear_tag / recount_own / recount_any)", "Bắt buộc version khi thẻ đã có updated_at (cờ conflict:true nếu lệch). COUNTER nhận message:'Đã ghi nhận'."],
            ["saveCount2", "count2_other / approve_count2", "Ghi đếm lần 2 hoặc accept (khi Chờ Giám sát duyệt). Chặn trùng count1_by và chặn ghi lặp COUNTER."],
            ["approveDiff", "approve_diff", "status ∈ {'Đã duyệt','Điều chỉnh'}, reason bắt buộc, adjusted_qty bắt buộc khi 'Điều chỉnh'."],
            ["uploadPhoto / getPhoto", "upload_photo / Đã đăng nhập", "uploadPhoto kiểm tra magic bytes JPEG ≤ 2MB, xóa ảnh cũ; getPhoto kiểm tra thư mục CFG.PHOTO_FOLDER ≤ 2MB trả dataUri."],
            ["getDashboard / getDashboardDiffs", "view_dashboard / export_excel", "Cache theo byte thực (< 98KB); tự rút gọn diffs xuống 300 dòng (diffsTruncated:true) và tải đủ qua getDashboardDiffs."],
            ["reprintTag / systemDiag", "reprint_tag / system_diag", "In lại 1 thẻ (reason ≤ 300 ký tự) / Chẩn đoán tình trạng sheet và chế độ bảo vệ email ADMIN."],
        ],
        [4.2, 4.0, 9.0],
    )

    add_h1(doc, "6. Cơ chế bảo mật (BE & FE)")
    add_bullet(doc, "Băm PIN & Token phiên: ", "PIN băm bằng HMAC-SHA256(salt + ':' + pin, PIN_PEPPER); PIN_PEPPER và TOKEN_HMAC_SECRET tạo 1 lần dưới LockService trong setup/migrate và lưu ScriptProperties (doPost chỉ đọc). Token ký HMAC-SHA256 mang trường pv (8 ký tự cuối hash PIN) nên đổi/đặt lại PIN lập tức vô hiệu token cũ. Chặn PIN yếu (lặp, liên tiếp, blocklist phổ biến, ngày sinh ddmmyy) và tính băm giả cho tài khoản không tồn tại.")
    add_bullet(doc, "Giới hạn thử sai & Nhật ký bảo mật: ", "Khóa 10 phút sau 5 lần sai/tài khoản; bộ đếm toàn cục cố định 60 lần sai/10 phút (không giữ LockService) chỉ chặn tài khoản không tồn tại hoặc đang có lượt sai. logSecurity_ có throttle tối đa 1 dòng/sự kiện/tài khoản/phút và 200 dòng/giờ.")
    add_bullet(doc, "Đếm mù tuyệt đối & Chống Formula Injection: ", "Mọi trường hệ thống, trạng thái nhóm và số đếm người khác bị lọc ở BE (clean_, historyForRole_, lookupItem); COUNTER bị giới hạn 1 lượt ghi/thẻ/vòng. Mọi dữ liệu chuỗi ghi vào Sheet đều qua setValuesSafe_/setValueSafe_ (luôn tiền tố hóa = + - @ \\t \\r); scanFormulas_() phát hiện mọi công thức ngoài danh sách cho phép.")
    add_bullet(doc, "Bảo vệ Sheet & Header Netlify: ", "doPost kiểm tra ALLOWED_SHEETS; menu onOpen() luôn hiển thị đầy đủ để tránh lỗi ẩn email ở AuthMode.LIMITED, còn requireMenuRole_() áp dụng fail-closed khi bấm từng nút khi đã có email ADMIN (có emergencyOpenMenuBypass() 5 phút ghi nhật ký). Nguyên tắc bắt buộc: chỉ chia sẻ quyền Editor Google Sheet cho ADMIN. netlify.toml cấu hình CSP chặt (script-src 'self' không dùng unsafe-eval; bộ tính biểu thức số lượng evalQtyExpression dùng parser toán học thuần, connect-src chỉ tới script.google.com/script.googleusercontent.com), X-Frame-Options: DENY, Permissions-Policy: camera=(self), /sw.js no-cache.")

    add_h1(doc, "7. Hướng dẫn triển khai từng bước và kế hoạch quay lui")
    deploy_steps = [
        "1. Tạo bản sao Google Sheet hiện hành trong Google Drive để thử nghiệm trước.",
        "2. Mở Tiện ích mở rộng → Apps Script: dán backend/Code.gs vào file .gs, bật hiển thị manifest trong Cài đặt dự án và dán backend/appsscript.json → Lưu.",
        "3. Chạy hàm runTests và selfTestTextCells trong Apps Script Editor để xác nhận 100% PASS.",
        "4. Tải lại Google Sheet → chạy '🔐 Đăng ký file vào ALLOWED_SHEETS' → chạy '📦 Chạy Migrate dữ liệu an toàn' (khởi tạo khóa bảo mật, băm Người dùng, backfill count1_by/printed_at, đồng bộ nhóm).",
        "5. Mở Apps Script → Cài đặt dự án → Thuộc tính tập lệnh, sao lưu giá trị PIN_PEPPER vào kho mật khẩu nội bộ.",
        "6. Nếu sheet Người dùng trống, chạy '🛠️ Cài đặt' hoặc '➕ Thêm / đặt lại PIN' để tạo Quản trị đầu tiên (nhớ điền email Google ở cột G).",
        "7. Trong Apps Script chọn Triển khai → Quản lý các bản triển khai → Chỉnh sửa → Phiên bản mới → Triển khai (giữ nguyên URL /exec cũ để không ảnh hưởng QR đã in).",
        "8. Trên Netlify → Site configuration → Environment variables: khai báo API_URL = URL /exec vừa triển khai; đẩy mã FE lên nhánh main để lệnh build 'node tools/gen-config.mjs' tự sinh js/config.js.",
        "9. Lặp lại bước 2–7 trên file Google Sheet chính thức sau khi bản sao đạt nghiệm thu.",
    ]
    for s in deploy_steps:
        p = doc.add_paragraph(s)
        p.paragraph_format.space_after = Pt(2)
    add_callout(
        doc,
        "Kế hoạch quay lui (Rollback)",
        "• Quay lui BE: Apps Script → Quản lý các bản triển khai → chọn lại số phiên bản trước đó → Triển khai (giữ nguyên URL).\n"
        "• Quay lui FE: Netlify → Deploys → chọn bản deploy ổn định trước → Publish deploy.\n"
        "• Không xóa ScriptProperties khi quay lui để tránh mất PIN_PEPPER.",
    )

    add_h1(doc, "8. Sao lưu và khôi phục (Disaster Recovery)")
    add_callout(
        doc,
        "Cảnh báo quan trọng khi khôi phục từ bản sao Google Drive",
        "Mỗi bản sao tự động trong thư mục 'Kiểm đếm - Sao lưu' là một file Google Sheet có sheetId khác và KHÔNG mang theo ScriptProperties (PIN_PEPPER, TOKEN_HMAC_SECRET, ALLOWED_SHEETS). Nếu dùng trực tiếp file sao lưu làm file chính, mọi thẻ QR đã in (trỏ sheetId cũ) sẽ không mở vào file mới và mọi PIN băm sẽ không khớp nếu thiếu PIN_PEPPER.",
        bg="FFFBEB", border="D97706", title_rgb=(0x92, 0x40, 0x0E),
    )
    add_bullet(doc, "Phương án ưu tiên (giữ nguyên sheetId & QR đã in): ", "Mở file sao lưu, copy dữ liệu các tab (Tags *, Người dùng, Cấu hình, Dự án, History) và Dán chỉ giá trị (Ctrl+Shift+V) vào file Google Sheet chính hiện tại → chạy 'Sửa lỗi công thức (#ERROR!)' và 'Migrate dữ liệu an toàn'. Giữ nguyên ScriptProperties của file chính.")
    add_bullet(doc, "Phương án khi mất hoàn toàn file gốc (đổi sheetId): ", "Dùng file sao lưu làm file chính → dán Code.gs & appsscript.json → chạy 'Đăng ký file vào ALLOWED_SHEETS' → khôi phục PIN_PEPPER từ kho mật khẩu nội bộ (nếu mất PIN_PEPPER: chạy Migrate để sinh khóa mới rồi dùng menu 'Thêm / đặt lại PIN người dùng' cấp lại PIN cho từng tài khoản). Các thẻ QR cũ cần in lại cho kỳ tiếp theo.")

    add_h1(doc, "9. Giới hạn, hạn mức và kiểm thử")
    add_bullet(doc, "Hạn mức Google Apps Script: ", "Thời gian tối đa 6 phút/lần chạy (runPrintQR_ tự dừng an toàn trước 4.5 phút); giới hạn in 200 thẻ/lần, tạo thẻ trống 2.000 thẻ/lần; ScriptCache tối đa 100KB/khóa (Dashboard tự rút gọn diffs xuống 300 dòng khi > 95KB).")
    add_bullet(doc, "Số đo hiệu năng 5.000 thẻ & 10 người dùng đồng thời: ", "Chưa đo trên Google Sheet thật (đã chuẩn bị sẵn hàm loadTest() đo avg/p95 saveTag 20 lần + getTagListV2(5000) và concurrencyTest() bắn 10 saveTag song song; xem TEST_REPORT.md).")
    add_bullet(doc, "Cách chạy kiểm thử: ", "Trong Apps Script Editor chọn và chạy lần lượt: runTests (39 assertion thuần), selfTestTextCells (đã PASS 8/8 trên Sheet thật), roundTripInjectionTest, integrationTest, loadTest, concurrencyTest. Phía FE chạy lệnh: node --test tests/core.test.mjs tests/contract.test.mjs (19/19 PASS).")

    add_h1(doc, "10. Lịch bảo trì vận hành")
    add_bullet(doc, "Mỗi đợt kiểm kê (đầu và cuối kỳ): ", "Chạy 'Kiểm tra hệ thống' (xác nhận 0 công thức lạ và chế độ fail-closed email ADMIN đang bật), rà soát sheet 'Nhật ký bảo mật' (các sự kiện LOGIN_LOCKED, COUNTER_REPEAT_WRITE, MANUAL_PASTE_LOCKED_PERIOD), thực hiện Khóa kỳ & Sao lưu cuối kỳ.")
    add_bullet(doc, "Định kỳ theo quý: ", "Chạy 'Dọn ảnh QR mồ côi trên Drive', rà soát danh sách tài khoản trong sheet 'Người dùng' (chuyển nhân sự nghỉ việc sang 'Ngừng'), kiểm tra bản sao lưu PIN_PEPPER trong kho mật khẩu nội bộ và xoay vòng triển khai nếu cần.")

    out = os.path.join(DOCS_DIR, "03_Phu_Luc_Ky_Thuat.docx")
    doc.save(out)
    print("WROTE:", out)


if __name__ == "__main__":
    build_doc1()
    build_doc2()
    build_doc3()
