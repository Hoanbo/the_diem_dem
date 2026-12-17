"""
build_docs_full_2_1_2.py — Sinh bộ tài liệu chi tiết đầy đủ 11 mục (theo đúng cấu trúc
The_Kiem_Dem_QR_-_Ban_Quan_Ly_v3.1.docx và Ban_Ky_Thuat_IT_v3.1.docx), đồng bộ 100%
với mã nguồn phiên bản 2.1.2:
  1) docs/The_Kiem_Dem_QR_-_Ban_Quan_Ly_2.1.2.docx    (Bản Quản lý & Vận hành — không thuật ngữ IT)
  2) docs/The_Kiem_Dem_QR_-_Ban_Ky_Thuat_IT_2.1.2.docx (Bản Kỹ thuật IT — đầy đủ API, bảo mật, triển khai)

Giữ nguyên toàn bộ hình ảnh Google Sheet gốc từ bản nền + 4 ảnh cấp quyền lần đầu +
sơ đồ vận hành, đồng thời thay toàn bộ ảnh Web bằng 10 ảnh chụp 2.1.2 mới nhất.
"""

from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

V2_PATH = Path(
    r"C:\Users\MSI\.gemini\antigravity\brain\069e3f7b-b5c9-48e2-944a-7183da9d3a79\.user_uploaded\media_1797240718704_dd294da1.docx"
)
BASE_DIR = Path(r"c:\Users\MSI\Documents\GitHub\the_diem_dem")
IMG_212 = BASE_DIR / "docs" / "images_212"
IMG_V31 = IMG_212 / "_v31_extracted"
OUT_DIR = BASE_DIR / "docs"
OUT_EXEC = OUT_DIR / "The_Kiem_Dem_QR_-_Ban_Quan_Ly.docx"
OUT_IT = OUT_DIR / "The_Kiem_Dem_QR_-_Ban_Ky_Thuat_IT.docx"

UPDATED_DATE = "16/12/2026"


# ---------- XML & formatting helpers ----------

def apply_spacing(p, before_pt=0, after_pt=5.5, line_mult=1.2):
    pf = p.paragraph_format
    pf.space_before = Pt(before_pt)
    pf.space_after = Pt(after_pt)
    pf.line_spacing = line_mult


def attach_bullet_xml(p, num_id="2", ilvl="0"):
    pPr = p._p.get_or_add_pPr()
    numPr = OxmlElement("w:numPr")
    ilvl_el = OxmlElement("w:ilvl")
    ilvl_el.set(qn("w:val"), ilvl)
    numId_el = OxmlElement("w:numId")
    numId_el.set(qn("w:val"), num_id)
    numPr.append(ilvl_el)
    numPr.append(numId_el)
    pPr.append(numPr)


def insert_paragraph_after(ref_elm, text="", style=None, doc=None, before_pt=0, after_pt=5.5, line_mult=1.2):
    new_p = OxmlElement("w:p")
    ref_elm.addnext(new_p)
    p = docx.text.paragraph.Paragraph(new_p, doc)
    if style:
        p.style = style
    apply_spacing(p, before_pt=before_pt, after_pt=after_pt, line_mult=line_mult)
    if text:
        r = p.add_run(text)
        if not (style and style.startswith("Heading")):
            r.font.size = Pt(10.5)
    return p


def insert_heading_after(ref_elm, text, level=2, doc=None):
    style = f"Heading {level}"
    before = 12 if level == 2 else 9
    return insert_paragraph_after(ref_elm, text, style=style, doc=doc, before_pt=before, after_pt=5, line_mult=1.15)


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def set_cell_borders(cell, color="BFC5CC", sz="4", left_color=None, left_sz=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), left_sz if (side == "left" and left_sz) else sz)
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), left_color if (side == "left" and left_color) else color)
        tcBorders.append(b)
    tcPr.append(tcBorders)


def set_cell_margins(cell, top=90, bottom=90, left=130, right=130):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_callout_after(ref_elm, title, body, kind="tip", doc=None):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.5)
    fill = "EEF6FF" if kind == "tip" else "FEF3C7"
    left_c = "2563EB" if kind == "tip" else "D97706"
    set_cell_shading(cell, fill)
    set_cell_borders(cell, color=fill, sz="4", left_color=left_c, left_sz="24")
    set_cell_margins(cell, top=110, bottom=110, left=170, right=150)

    p = cell.paragraphs[0]
    apply_spacing(p, before_pt=0, after_pt=2, line_mult=1.2)
    r_title = p.add_run(title + ": ")
    r_title.bold = True
    r_title.font.size = Pt(10)
    r_title.font.color.rgb = RGBColor(0x1E, 0x40, 0xAF) if kind == "tip" else RGBColor(0x92, 0x40, 0x0E)
    r_body = p.add_run(body)
    r_body.font.size = Pt(10)
    r_body.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    ref_elm.addnext(tbl._tbl)
    return tbl._tbl


def add_bullets_after(ref_elm, items, doc=None):
    cur = ref_elm
    for lead, text in items:
        p = insert_paragraph_after(cur, "", style="Normal", doc=doc, before_pt=0, after_pt=5, line_mult=1.2)
        attach_bullet_xml(p, num_id="2", ilvl="0")
        if lead:
            r1 = p.add_run(lead)
            r1.bold = True
            r1.font.size = Pt(10.5)
        r2 = p.add_run(text)
        r2.font.size = Pt(10.5)
        cur = p._p
    return cur


def add_image_with_caption(ref_elm, img_path, caption, width_in=5.8, doc=None):
    img_path = Path(img_path)
    if not img_path.exists():
        return ref_elm
    p_img = insert_paragraph_after(ref_elm, "", style="Normal", doc=doc, before_pt=6, after_pt=2, line_mult=1.0)
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p_img.add_run()
    run.add_picture(str(img_path), width=Inches(width_in))

    p_cap = insert_paragraph_after(p_img._p, "", style="Normal", doc=doc, before_pt=0, after_pt=8, line_mult=1.15)
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rc = p_cap.add_run(caption)
    rc.italic = True
    rc.font.size = Pt(9.5)
    rc.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
    return p_cap._p


def add_two_images_after(ref_elm, img1, cap1, img2, cap2, width_in=2.7, doc=None):
    img1, img2 = Path(img1), Path(img2)
    if not (img1.exists() and img2.exists()):
        return ref_elm
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    for row in tbl.rows:
        for cell in row.cells:
            set_cell_borders(cell, color="FFFFFF", sz="0")
            set_cell_margins(cell, top=40, bottom=40, left=60, right=60)
    for col_i, (img, cap) in enumerate(((img1, cap1), (img2, cap2))):
        c_img = tbl.cell(0, col_i)
        c_img.width = Inches(3.25)
        p0 = c_img.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        apply_spacing(p0, before_pt=2, after_pt=2, line_mult=1.0)
        p0.add_run().add_picture(str(img), width=Inches(width_in))

        c_cap = tbl.cell(1, col_i)
        c_cap.width = Inches(3.25)
        p1 = c_cap.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        apply_spacing(p1, before_pt=0, after_pt=6, line_mult=1.15)
        rc = p1.add_run(cap)
        rc.italic = True
        rc.font.size = Pt(9)
        rc.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
    ref_elm.addnext(tbl._tbl)
    return tbl._tbl


def add_styled_row(table, values, fill=None):
    row = table.add_row()
    for i, val in enumerate(values):
        cell = row.cells[i]
        p = cell.paragraphs[0]
        apply_spacing(p, before_pt=0, after_pt=2, line_mult=1.18)
        r = p.add_run(val)
        r.font.size = Pt(9.5)
        if i == 0:
            r.bold = True
        set_cell_borders(cell, color="CBD5E1", sz="4")
        set_cell_margins(cell, top=65, bottom=65, left=100, right=100)
        if fill:
            set_cell_shading(cell, fill)
    return row


def add_simple_table_after(ref_elm, headers, rows, col_widths_in, doc=None):
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    for i, h in enumerate(headers):
        cell = tbl.cell(0, i)
        cell.width = Inches(col_widths_in[i])
        set_cell_shading(cell, "1E3A8A")
        set_cell_borders(cell, color="1E3A8A", sz="4")
        set_cell_margins(cell, top=75, bottom=75, left=100, right=100)
        p = cell.paragraphs[0]
        apply_spacing(p, before_pt=0, after_pt=2, line_mult=1.15)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r_idx, r_vals in enumerate(rows):
        row = tbl.add_row()
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for i, val in enumerate(r_vals):
            cell = row.cells[i]
            cell.width = Inches(col_widths_in[i])
            set_cell_shading(cell, bg)
            set_cell_borders(cell, color="CBD5E1", sz="4")
            set_cell_margins(cell, top=65, bottom=65, left=100, right=100)
            p = cell.paragraphs[0]
            apply_spacing(p, before_pt=0, after_pt=2, line_mult=1.18)
            r = p.add_run(val)
            r.font.size = Pt(9.5)
            if i == 0:
                r.bold = True
    ref_elm.addnext(tbl._tbl)
    return tbl._tbl


def find_para(doc, prefix):
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix):
            return p
    raise ValueError(f"Không tìm thấy đoạn bắt đầu bằng: {prefix!r}")


def remove_element(elm):
    parent = elm.getparent()
    if parent is not None:
        parent.remove(elm)


def refresh_sections_6_and_7(doc, t_menu, is_it=False):
    """
    Thay thế toàn bộ ảnh & nội dung cũ từ bản nền ở Mục 6.2, 6.3, 6.4 và Mục 7
    bằng đúng cấu trúc 15 nút mới, ảnh mới và Sheet Tổng quan mới.
    """
    # 1) Mục 6.2: thay ảnh Hình 5 cũ bằng sheet_menu_du_an_the.png + đổi tên mục 3
    try:
        p_h5_cap = find_para(doc, 'Hình 5: Menu tổng "Thẻ kiểm đếm" khi mở menu con "Dự án & thẻ"')
        p_h5_img = p_h5_cap._p.getprevious()
        anchor = p_h5_img.getprevious()
        remove_element(p_h5_img)
        remove_element(p_h5_cap._p)
        add_image_with_caption(
            anchor,
            IMG_212 / "sheet_menu_du_an_the.png",
            'Hình 5: Menu con "📁 Dự án & thẻ" gồm 4 nút chức năng (chỉ Quản trị)',
            width_in=4.8,
            doc=doc,
        )
    except ValueError:
        pass
    try:
        p_reset = find_para(doc, "3) 🔢 Đánh lại số thứ tự thẻ từ 1")
        p_reset.text = "3) 🔢 Đồng bộ / Đánh lại số thẻ"
    except ValueError:
        pass

    # 2) Mục 6.3: xóa sạch toàn bộ nội dung & ảnh cũ (6 nút Bảo trì cũ) từ "6.3. Menu con" đến trước "6.4. Bảng tra nhanh"
    p_63 = find_para(doc, '6.3. Menu con "⚙️ Bảo trì"')
    p_64 = find_para(doc, '6.4. Bảng tra nhanh toàn bộ nút trong menu "Thẻ kiểm đếm')
    body_elms = list(doc.element.body)
    idx_63 = body_elms.index(p_63._p)
    idx_64 = body_elms.index(p_64._p)
    anchor_63 = p_63._p.getprevious()
    for el in body_elms[idx_63:idx_64]:
        remove_element(el)

    # Dựng lại 6.3 (Kỳ kiểm kê — 3 nút) và 6.4 (Quản trị & Bảo trì — 4 nút)
    cur = insert_heading_after(anchor_63, '6.3. Menu con "📅 Kỳ kiểm kê" (3 nút — chỉ Quản trị)', level=2, doc=doc)._p
    cur = add_image_with_caption(
        cur,
        IMG_212 / "sheet_menu_ky_kiem_ke.png",
        'Menu con "📅 Kỳ kiểm kê" gồm 3 nút quản lý đợt kiểm kê toàn kho và chế độ hằng ngày',
        width_in=4.8,
        doc=doc,
    )
    cur = add_bullets_after(
        cur,
        [
            ("1) 🚀 Bắt đầu kỳ kiểm kê toàn kho: ", "Dùng khi mở đợt kiểm kê định kỳ (cuối tháng/quý/năm). Nhập tên kỳ (VD: KK-T12-2026), hệ thống tự ghi mốc cắt tồn kho (Cut-off) và cho chọn sao lưu + đặt lại số đếm về trống (giữ nguyên mã thẻ QR đã in) hoặc giữ nguyên số đang có."),
            ("2) 🔒 Khóa sổ & Sao lưu kỳ kiểm kê: ", "Dùng khi kết thúc đợt kiểm kê. Thống kê số thẻ chưa đếm / chờ đếm lần 2 / chờ duyệt, yêu cầu xác nhận 2 lần, tự tạo 1 bản sao lưu vào Google Drive và khóa toàn bộ thao tác ghi (kể cả tự khôi phục khi có người sửa tay trên Sheet)."),
            ("3) 🔄 Về chế độ Kiểm đếm hằng ngày: ", "Mở khóa sau khi chốt sổ, xóa tên kỳ và mốc cắt tồn kho để kho quay lại vận hành kiểm đếm hằng ngày bình thường."),
        ],
        doc,
    )

    cur = insert_heading_after(cur, '6.4. Menu con "⚙️ Quản trị & Bảo trì" (4 nút — chỉ Quản trị)', level=2, doc=doc)._p
    cur = add_image_with_caption(
        cur,
        IMG_212 / "sheet_menu_quan_tri.png",
        'Menu con "⚙️ Quản trị & Bảo trì" đã tinh gọn còn đúng 4 nút cốt lõi',
        width_in=4.8,
        doc=doc,
    )
    cur = add_bullets_after(
        cur,
        [
            ("1) ➕ Thêm / đặt lại PIN người dùng: ", "Thêm nhân sự mới (Nhân viên / Giám sát / Quản trị) hoặc cấp lại PIN cho người quên. Sinh mã PIN tạm 6 số chỉ hiện 1 lần và bắt buộc đổi PIN cá nhân ở lần đăng nhập đầu. Dùng được ngay cả khi tab Người dùng đang ẩn."),
            ("2) 🙈 Ẩn & khóa bảo vệ sheet Người dùng: ", "Ẩn tab Người dùng và đặt khóa bảo vệ (biểu tượng ổ khóa 🔒) chỉ cho Quản trị chủ file chỉnh sửa. Khi cần mở lại, chọn Xem → Trang tính ẩn → Người dùng."),
            ("3) 🛠️ Cài đặt / Khởi tạo hệ thống: ", "Khởi tạo file lần đầu hoặc làm mới toàn bộ cấu trúc: tự động đăng ký quyền truy cập web (ALLOWED_SHEETS), chuẩn hóa sheet Cấu hình gọn 7 thông số, chuẩn hóa sheet Người dùng, bật ghi email sửa tay và cài trigger phân quyền menu theo vai trò."),
            ("4) 🔍 Kiểm tra & Sửa lỗi công thức: ", "Gộp tự động dò dấu ngăn công thức (#ERROR!) và kiểm tra toàn diện hệ thống (công thức lạ, dự án, ảnh QR, bảo vệ email ADMIN)."),
        ],
        doc,
    )

    # 3) Mục 6.5: Thay toàn bộ bảng tra nhanh cũ (chứa nút cũ) bằng bảng tra nhanh đúng 15 nút mới
    p_64.text = '6.5. Bảng tra nhanh toàn bộ 15 nút trong menu "Thẻ kiểm đếm 📱"'
    menu_anchor = t_menu._tbl.getprevious()
    remove_element(t_menu._tbl)
    rows_15 = [
        ["Menu chính → 🖨️ In mã QR...", "Tạo bản in A4/A5 trên tab In_QR (tối đa 200 thẻ/lần).", "Giám sát / Quản trị; qr_mode=external in ~2–3 giây."],
        ["Menu chính → 🔁 In lại 1 thẻ hỏng / mất...", "In lại đúng 1 thẻ bị rách/mất (giữ nguyên mã cũ) + ghi lịch sử.", "Giám sát / Quản trị; bắt buộc nhập lý do."],
        ["Menu chính → 📥 Cập nhật tồn kho từ sheet", "Kiểm tra dữ liệu tồn kho theo dòng và nạp SUM cho các thẻ.", "Quản trị; dự án lỗi được bỏ qua và báo rõ."],
        ["Menu chính → 📊 Làm mới Tổng quan + Đối soát", "Cập nhật số liệu Sheet Tổng quan (giữ biểu đồ tự vẽ) và Đối soát.", "Giám sát / Quản trị."],
        ["Dự án & thẻ → ➕ Thêm dự án mới", "Tạo dự án mới + sheet tồn kho + sheet Tags đầy đủ công thức.", "Quản trị; mã dự án viết hoa không dấu."],
        ["Dự án & thẻ → 🔖 Tạo thêm thẻ trống...", "Tạo thêm tối đa 2.000 thẻ trống nối tiếp mã hiện có.", "Quản trị; bộ đếm TAG_MAX chống trùng mã."],
        ["Dự án & thẻ → 🔢 Đồng bộ / Đánh lại số thẻ", "Đồng bộ bộ đếm sau khi xóa thẻ thừa (NO) hoặc đánh lại từ 1 (YES).", "Quản trị; tự chặn YES nếu đã có thẻ in/đếm."],
        ["Dự án & thẻ → 🔒 Chốt lại SUM cho thẻ đã đếm", "Cập nhật SUM mới cho thẻ cảnh báo 'Invent đổi sau khi kiểm'.", "Quản trị; chốt đồng loạt theo nhóm."],
        ["Kỳ kiểm kê → 🚀 Bắt đầu kỳ kiểm kê toàn kho", "Mở đợt kiểm kê toàn kho, tự ghi mốc cắt tồn kho.", "Quản trị; tùy chọn sao lưu & xóa số đếm cũ."],
        ["Kỳ kiểm kê → 🔒 Khóa sổ & Sao lưu kỳ kiểm kê", "Chốt sổ, khóa toàn bộ ghi và tự sao lưu 1 bản vào Drive.", "Quản trị; xác nhận 2 bước."],
        ["Kỳ kiểm kê → 🔄 Về chế độ Kiểm đếm hằng ngày", "Mở khóa và đưa hệ thống về chế độ Hằng ngày bình thường.", "Quản trị; chạy sau khi chốt sổ xong."],
        ["Quản trị → ➕ Thêm / đặt lại PIN người dùng", "Thêm tài khoản mới hoặc cấp lại PIN tạm 6 số (hiện 1 lần).", "Quản trị; hoạt động cả khi tab Người dùng đang ẩn."],
        ["Quản trị → 🙈 Ẩn & khóa bảo vệ sheet Người dùng", "Ẩn và đặt khóa bảo vệ tab Người dùng chỉ cho Quản trị.", "Quản trị; mở lại qua Xem → Trang tính ẩn."],
        ["Quản trị → 🛠️ Cài đặt / Khởi tạo hệ thống", "Đăng ký web, gọn Cấu hình 7 dòng, bật ghi email & trigger menu.", "Quản trị; chạy 1 lần khi cài file mới."],
        ["Quản trị → 🔍 Kiểm tra & Sửa lỗi công thức", "Tự dò dấu ngăn công thức (#ERROR!) và rà soát toàn hệ thống.", "Quản trị; chạy định kỳ hoặc khi thấy lỗi."],
    ]
    add_simple_table_after(
        menu_anchor,
        ["Vị trí nút trong menu (15 nút)", "Chức năng chính", "Quyền & Lưu ý"],
        rows_15,
        [2.3, 2.35, 1.85],
        doc=doc,
    )

    # 4) Mục 7: Xóa ảnh Tổng quan cũ + mô tả cũ, thay bằng ảnh Sheet Tổng quan mới siêu sạch
    p_h7 = find_para(doc, "7. Sheet Tổng quan")
    p_h8 = find_para(doc, "8. Nạp tồn kho: SUM nào được cập nhật?")
    body_elms = list(doc.element.body)
    idx_h7 = body_elms.index(p_h7._p)
    idx_h8 = body_elms.index(p_h8._p)
    for el in body_elms[idx_h7 + 1:idx_h8]:
        remove_element(el)

    cur7 = insert_paragraph_after(
        p_h7._p,
        "Sheet Tổng quan được dựng lại sạch sẽ mỗi khi bấm '📊 Làm mới Tổng quan + Đối soát'. "
        "Hệ thống chỉ cập nhật các bảng dữ liệu bên trái và TUYỆT ĐỐI giữ nguyên các biểu đồ bạn tự thiết kế ở vùng trống bên phải (cột F đến M).",
        style="Normal",
        doc=doc,
        before_pt=2,
        after_pt=5,
        line_mult=1.2,
    )._p
    cur7 = add_image_with_caption(
        cur7,
        IMG_212 / "sheet_tong_quan_moi.jpg",
        "Sheet Tổng quan thiết kế mới: 4 thẻ KPI ngang trên cùng, bảng trạng thái & Điểm cần lưu ý bên trái, biểu đồ trực quan bên phải",
        width_in=6.3,
        doc=doc,
    )
    cur7 = add_bullets_after(
        cur7,
        [
            ("Hàng 1–2 (Tiêu đề & Trạng thái): ", "Hiển thị tên báo cáo, chế độ hoạt động ('KIỂM ĐẾM HẰNG NGÀY' hoặc 'KỲ <tên kỳ>'), thời gian chụp và mốc cắt tồn kho (nếu có)."),
            ("Hàng 4–6 (4 Thẻ KPI lớn nằm ngang): ", "Tổng số nhóm hàng (kèm số thẻ đã đếm/đã gán), Đã kiểm đếm (kèm % hoàn thành), Tỷ lệ chính xác (kèm số nhóm khớp OK), và Nhóm lệch cần xử lý (kèm tổng thừa + / tổng thiếu -)."),
            ("Khối bên trái (A8:D20): ", "Bảng Chi tiết trạng thái nhóm (Khớp, Lệch dương, Lệch âm, Chưa kiểm/Đếm dở, Thiếu SL hệ thống, Tổng cộng) và hộp vàng 'ĐIỂM CẦN LƯU Ý' tóm tắt ngay các cảnh báo cần xử lý."),
            ("Khối bên phải (F8:M36 — Giữ nguyên biểu đồ tự vẽ): ", "Không bị xóa khi làm mới, để Quản lý đặt sẵn Biểu đồ Donut tỷ trọng trạng thái, Biểu đồ Cột tiến độ theo dự án và Biểu đồ 30 ngày gần nhất — số liệu tự nhảy theo mỗi lần làm mới."),
            ("Hai bảng tổng hợp bên dưới (A22 trở xuống): ", "Bảng Tiến độ theo Dự án (Tổng thẻ, Đã gán, Đã đếm, Chưa đếm, % Hoàn thành + dòng TỔNG CỘNG) và bảng Tiến độ 30 ngày gần nhất (tự lọc bỏ ngày cũ hơn 30 ngày)."),
        ],
        doc,
    )
    # 5) Làm sạch dòng cũ "In mã QR (nhập nhanh)" còn sót trong bảng xử lý sự cố từ bản nền
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                if "In mã QR (nhập nhanh)" in cell.text:
                    cell.text = "Bật cho phép cửa sổ bật lên (popup) trên trình duyệt hoặc mở bằng Chrome rồi bấm lại '🖨️ In mã QR...'."
    return cur7


def add_auth_first_time_section(doc, is_it=False):
    """Mục 6.0: Phân quyền hiển thị menu theo vai trò Email (ADMIN 15 nút / SUP 3 nút / Khác 0 nút) + 4 bước cấp quyền lần đầu."""
    p_61 = find_para(doc, "6.1. Nhóm nút tác vụ hằng ngày")
    prev_61 = p_61._p.getprevious()

    cur = insert_heading_after(
        prev_61,
        "6.0. Phân quyền hiển thị Menu theo Email & Cấp quyền chạy lệnh lần đầu",
        level=2,
        doc=doc,
    )._p
    intro_role = (
        "Menu \"Thẻ kiểm đếm 📱\" tự động hiển thị theo vai trò email người mở file Google Sheet (được kích hoạt bằng trigger tự động khi Quản trị chạy Cài đặt):"
        if not is_it
        else "Menu \"Thẻ kiểm đếm 📱\" được dựng bởi Installable Trigger onOpenInstalled_() (đăng ký qua setup() hoặc installMenuTrigger()) kết hợp kiểm tra quyền fail-closed tại requireMenuRole_() ở AuthMode.FULL:"
    )
    cur = insert_paragraph_after(cur, intro_role, style="Normal", doc=doc, before_pt=0, after_pt=5, line_mult=1.2)._p
    cur = add_simple_table_after(
        cur,
        ["Tài khoản mở Google Sheet", "Số nút hiển thị", "Chi tiết các nút & Quyền thực thi"],
        [
            ["Quản trị (ADMIN — có email trong sheet Người dùng)", "Đủ 15 nút", "4 nút chính + 4 nút 'Dự án & thẻ' + 3 nút 'Kỳ kiểm kê' + 4 nút 'Quản trị & Bảo trì'. Được chạy toàn bộ chức năng."],
            ["Giám sát (SUPERVISOR — có email trong sheet Người dùng)", "Chỉ 3 nút", "Chỉ thấy: In mã QR..., In lại 1 thẻ hỏng/mất..., Làm mới Tổng quan + Đối soát. Ẩn hoàn toàn 12 nút Quản trị."],
            ["Nhân viên (COUNTER) / Người xem (Viewer) / Email lạ", "0 nút (Ẩn hoàn toàn)", "Không hiển thị menu 'Thẻ kiểm đếm 📱' (với tài khoản Workspace hoặc quyền Viewer). Nếu Gmail cá nhân lạ có quyền Editor, 12 nút Quản trị bị ẩn và mọi lượt bấm vào 3 nút còn lại đều bị chặn ngay lập tức + ghi Nhật ký bảo mật."],
        ],
        [2.0, 1.15, 3.35],
        doc=doc,
    )
    cur = add_image_with_caption(
        cur,
        IMG_212 / "sheet_menu_admin_tong.jpg",
        "Menu 'Thẻ kiểm đếm 📱' khi mở bằng tài khoản Quản trị (ADMIN — hiển thị đủ 15 nút)",
        width_in=6.0,
        doc=doc,
    )
    cur = add_two_images_after(
        cur,
        IMG_212 / "sheet_menu_sup_3nut.jpg",
        "Tài khoản Giám sát (SUPERVISOR): chỉ thấy đúng 3 nút",
        IMG_212 / "sheet_menu_khong_quyen.png",
        "Tài khoản không có quyền / Viewer: không hiển thị menu",
        width_in=2.85,
        doc=doc,
    )
    cur = add_two_images_after(
        cur,
        IMG_212 / "sheet_menu_du_an_the.png",
        "Nhánh '📁 Dự án & thẻ' (4 nút — chỉ ADMIN)",
        IMG_212 / "sheet_menu_ky_kiem_ke.png",
        "Nhánh '📅 Kỳ kiểm kê' (3 nút — chỉ ADMIN)",
        width_in=2.85,
        doc=doc,
    )
    cur = add_two_images_after(
        cur,
        IMG_212 / "sheet_menu_quan_tri.png",
        "Nhánh '⚙️ Quản trị & Bảo trì' (4 nút — chỉ ADMIN)",
        IMG_212 / "sheet_khoa_nguoi_dung.png",
        "Chức năng '🙈 Ẩn & khóa bảo vệ sheet Người dùng' (biểu tượng ổ khóa 🔒)",
        width_in=2.85,
        doc=doc,
    )

    cur = add_callout_after(
        cur,
        "Cách Quản trị (ADMIN) mở lại sheet 'Người dùng' đã ẩn & khóa để chỉnh sửa",
        "• Cách 1 (Nhanh nhất — không cần hiện tab): Để thêm người mới, đổi vai trò, đổi email hoặc cấp lại PIN, chỉ cần bấm '⚙️ Quản trị & Bảo trì → ➕ Thêm / đặt lại PIN người dùng' và nhập cùng tên tài khoản — hệ thống tự cập nhật thẳng vào sheet kể cả khi đang ẩn.\n"
        "• Cách 2 (Mở tab để xem / chuyển trạng thái 'Ngừng' / xóa tài khoản cũ): Trên thanh công cụ Google Sheet chọn Xem (View) → Trang tính ẩn (Hidden sheets) → chọn 'Người dùng' (hoặc bấm biểu tượng ☰ góc dưới bên trái cạnh dấu '+' → chọn 'Người dùng'). Vì bạn là Quản trị chủ file, bạn vẫn có quyền sửa trực tiếp dù tab có ổ khóa 🔒 (ổ khóa chỉ chặn người khác sửa). Sửa xong bấm lại '🙈 Ẩn & khóa bảo vệ sheet Người dùng' để ẩn lại.",
        kind="tip",
        doc=doc,
    )

    cur = add_callout_after(
        cur,
        "Nhắc nhở cập nhật tồn kho đầu ngày (áp dụng cho cả Quản trị và Giám sát)",
        "Mỗi khi Quản trị (ADMIN) hoặc Giám sát (SUPERVISOR) mở Google Sheet trong ngày, hệ thống tự kiểm tra 2 bước: (1) Hôm nay đã dán dữ liệu tồn kho mới vào tab tồn kho (POSM, phutung...) chưa, và (2) Đã chạy '📥 Cập nhật tồn kho từ sheet' sau khi dán chưa.\n"
        "• Nếu CHƯA dán tồn kho mới hôm nay: hộp thoại nhắc rõ ngày giờ dán gần nhất — bấm YES để mở thẳng tab tồn kho dán ngay, bấm NO để tắt nhắc đến hết ngày (theo từng tài khoản).\n"
        "• Nếu ĐÃ dán tồn kho mới hôm nay nhưng CHƯA chạy đồng bộ: Quản trị bấm YES để chạy thẳng '📥 Cập nhật tồn kho từ sheet'; Giám sát nhận thông báo nhắc báo Quản trị chạy đồng bộ.\n"
        "• Nếu hôm nay đã dán và đã chạy đồng bộ (hoặc kỳ đang khóa): không hiện hộp thoại làm phiền.",
        kind="tip",
        doc=doc,
    )
    cur = add_image_with_caption(
        cur,
        IMG_212 / "sheet_nhac_ton_kho_dau_ngay.png",
        "Hộp thoại tự động nhắc nhở cập nhật tồn kho đầu ngày khi Quản trị / Giám sát mở Google Sheet",
        width_in=5.8,
        doc=doc,
    )

    intro = (
        "Cấp quyền chạy lệnh lần đầu (chỉ làm 1 lần duy nhất): Khi lần đầu tiên bấm nút trên một tài khoản Google mới, Google yêu cầu xác nhận ủy quyền theo 4 bước:"
    )
    cur = insert_paragraph_after(cur, intro, style="Normal", doc=doc, before_pt=6, after_pt=5, line_mult=1.2)._p
    cur = add_bullets_after(
        cur,
        [
            ("Bước 1 — Xác nhận ủy quyền: ", "Hộp thoại \"Phải uỷ quyền\" hiện lên → bấm OK."),
            ("Bước 2 — Chọn tài khoản Google: ", "Chọn đúng tài khoản Google của Quản trị/Giám sát → bấm Tiếp tục."),
            ("Bước 3 — Bỏ qua cảnh báo ứng dụng nội bộ: ", "Ở màn hình \"Google chưa xác minh ứng dụng này\" → bấm Nâng cao rồi bấm dòng \"Truy cập ... (không an toàn)\". Đây là cảnh báo mặc định của Google cho ứng dụng tự viết nội bộ, hoàn toàn an toàn."),
            ("Bước 4 — Cho phép quyền truy cập: ", "Tích chọn đủ các ô quyền → bấm Tiếp tục để hoàn tất."),
        ],
        doc,
    )
    cur = add_two_images_after(
        cur,
        IMG_V31 / "image19.png",
        "Bước 1: Hộp thoại 'Phải uỷ quyền' → bấm OK",
        IMG_V31 / "image20.png",
        "Bước 2: Chọn tài khoản Google → bấm Tiếp tục",
        width_in=2.75,
        doc=doc,
    )
    cur = add_two_images_after(
        cur,
        IMG_V31 / "image21.png",
        "Bước 3: Bấm Nâng cao → 'Truy cập ... (không an toàn)'",
        IMG_V31 / "image22.png",
        "Bước 4: Tích chọn quyền → bấm Tiếp tục",
        width_in=2.75,
        doc=doc,
    )
    return cur


def update_section_5_paper_rule(doc):
    """Cập nhật Mục 5 khẳng định Thẻ giấy là dữ liệu chuẩn tại hiện trường."""
    p_5 = find_para(doc, "5. Thẻ ngoài thực tế")
    add_callout_after(
        p_5._p,
        "Nguyên tắc đối chiếu tại hiện trường",
        "Thẻ giấy dán trực tiếp tại pallet/vị trí là dữ liệu chuẩn ngoài kho. Trước khi đếm, nhân viên xem thông tin trên thẻ giấy, quét mã QR trên thẻ để kiểm tra đối chiếu thông tin trên web, sau đó mới tiến hành đếm thực tế và nhập số liệu lên web.",
        kind="tip",
        doc=doc,
    )


def update_print_qr_speed_tip(doc, is_it=False):
    """Bổ sung hướng dẫn tốc độ in QR (qr_mode: drive_cache vs external) ở mục 6.1."""
    p_print = find_para(doc, "1) 🖨️ In mã QR...")
    tip = (
        "Mẹo tối ưu tốc độ in QR: Hệ thống cho phép in tối đa 200 thẻ/lần (tạo mới tối đa 2.000 thẻ trống/lần). "
        "Nếu cần in gấp đợt đầu (50–200 thẻ chỉ mất 2–3 giây), mở tab 'Cấu hình' và đổi dòng qr_mode từ drive_cache sang external. "
        "Khi muốn lưu ảnh QR cố định trên Google Drive (độc lập với server QR bên ngoài), giữ qr_mode = drive_cache — lần in đầu sẽ lưu ảnh vào Drive, các lần in lại cùng dải thẻ chỉ mất 2–3 giây."
        if not is_it
        else "Tối ưu runPrintQR_: Ở chế độ qr_mode = drive_cache, hệ thống cấp quyền xem 1 lần ở cấp thư mục Drive (qrFolder.setSharing) thay vì từng file, tải theo lô 20 bằng UrlFetchApp.fetchAll và ghi toàn bộ cột C (=IMAGE + nhãn) trong 1 lệnh setValues duy nhất. Khi cần in tức thì ~2–3 giây cho 50–200 thẻ mới, chuyển Cấu hình → qr_mode = external."
    )
    add_callout_after(p_print._p, "Tốc độ in & giới hạn thẻ", tip, kind="tip", doc=doc)


# =============================================================================
# BẢN 1: QUẢN LÝ & VẬN HÀNH (ĐẦY ĐỦ 11 MỤC, KHÔNG THUẬT NGỮ IT)
# =============================================================================
def build_executive_full():
    doc = docx.Document(str(V2_PATH))
    t0 = doc.tables[0]
    t_sheets = doc.tables[2]
    t_tag_fields = doc.tables[6]
    t_menu = doc.tables[12]
    t_err = doc.tables[15]

    # Banner thông tin tài liệu trang đầu (không ghi số phiên bản)
    p_ver = t0.rows[0].cells[0].add_paragraph()
    apply_spacing(p_ver, before_pt=4, after_pt=0, line_mult=1.2)
    rv = p_ver.add_run(
        f"Tài liệu Quản lý & Vận hành · Cập nhật: {UPDATED_DATE} · "
        f"Phụ trách: <TÊN_PHỤ_TRÁCH> (<LIÊN_HỆ>)\n"
        "Hỗ trợ 3 vai trò (Nhân viên / Giám sát / Quản trị), đếm mù khách quan, kiểm tra & đếm lần 2 theo nhóm, "
        "chế độ Chỉ xem không cần đăng nhập, quản lý kỳ kiểm kê, hàng đợi mất mạng thông minh và Bảng Tổng quan + Xuất Excel."
    )
    rv.font.size = Pt(9.5)
    rv.italic = True
    rv.font.color.rgb = RGBColor(0x1E, 0x40, 0xAF)

    # Mục 2 — Bổ sung 3 sheet hệ thống mới
    add_styled_row(
        t_sheets,
        [
            "Cấu hình",
            "Hệ thống",
            "Quản lý gọn 7 thông số nghiệp vụ: Chế độ hoạt động (Hằng ngày / Kỳ kiểm kê toàn kho), Tên kỳ kiểm kê, Trạng thái dữ liệu (Mở / Đã khóa), Mốc cắt tồn kho, Ngưỡng đếm lần 2 (2% / 1 đơn vị) và Chế độ in QR (external in nhanh 2–3 giây / drive_cache lưu Drive).",
        ],
    )
    add_styled_row(
        t_sheets,
        [
            "Người dùng",
            "Hệ thống (bảo mật)",
            "Danh sách tài khoản đăng nhập web (Họ tên, Mã PIN đã mã hóa, Vai trò Nhân viên / Giám sát / Quản trị, Trạng thái Hoạt động / Ngừng, Bắt buộc đổi PIN, Email). Nên ẩn và khóa bảo vệ chỉ cho Quản trị.",
        ],
    )
    add_styled_row(
        t_sheets,
        [
            "Nhật ký bảo mật",
            "Hệ thống",
            "Tự động ghi lại các sự kiện bảo mật (nhập sai PIN nhiều lần, tài khoản bị từ chối quyền, đổi/đặt lại PIN) để Quản trị theo dõi.",
        ],
    )

    # Mục 4 — Giao diện web
    p_41 = find_para(doc, "4.1. Chọn dự án và danh sách thẻ")
    p_42 = find_para(doc, "4.2. Trang một thẻ")

    # 4.0 Đăng nhập Tên + PIN, Chế độ Chỉ xem & Phân quyền 3 vai trò
    prev_41 = p_41._p.getprevious()
    cur = insert_heading_after(
        prev_41,
        "4.0. Đăng nhập Tên + mã PIN, Chế độ Chỉ xem & Phân quyền 3 vai trò",
        level=2,
        doc=doc,
    )._p
    cur = add_bullets_after(
        cur,
        [
            ("Chế độ Chỉ xem (chưa đăng nhập): ", "Khi quét mã QR thẻ giấy hoặc mở link web mà chưa đăng nhập, màn hình tự động ở chế độ 'Chưa đăng nhập (chỉ xem)': xem được ngay danh sách dự án, thông tin sản phẩm, quy cách, số lượng thực tế đã đếm và các vị trí khác của mã hàng để đối chiếu nhanh (vẫn ẩn số tồn hệ thống và khóa toàn bộ chỉnh sửa). Khi cần nhập hoặc sửa số liệu, bấm 🔑 Đăng nhập."),
            ("Đăng nhập Tên tài khoản + mã PIN (tối thiểu 6 số): ", "Mỗi nhân sự được Quản trị cấp Tên tài khoản và mã PIN tạm 6 số. Ở lần đăng nhập đầu tiên, hệ thống bắt buộc đổi sang PIN cá nhân mới (chặn PIN yếu như 111111, 123456 hoặc dạng ngày sinh). Hệ thống tự khóa 10 phút nếu nhập sai 5 lần liên tiếp và tự đăng xuất sau 30 phút không thao tác."),
            ("Nhân viên kiểm kê (Đếm mù tuyệt đối): ", "Chỉ thấy danh sách dự án và thẻ cần đếm (ẩn Bảng Tổng quan). Hệ thống ẩn hoàn toàn số lượng sổ sách (SUM), chênh lệch (Thừa/Thiếu), trạng thái nhóm và số đếm lần 1 của người khác khi cần đếm lần 2. Mỗi nhân viên chỉ ghi 1 lần cho mỗi vòng đếm và nhận thông báo 'Đã ghi nhận' để đảm bảo đếm hoàn toàn khách quan."),
            ("Giám sát: ", "Xem đầy đủ số hệ thống (SUM), chênh lệch, lịch sử đếm lần 1 & lần 2; có quyền mở Bảng Tổng quan trực tiếp, Xuất Excel, Duyệt đếm lần 2, Duyệt chênh lệch / Điều chỉnh (nhập số điều chỉnh + lý do bắt buộc), Gỡ thẻ, Đếm lại thẻ bất kỳ và In lại 1 thẻ hỏng/mất."),
            ("Quản trị: ", "Có toàn bộ quyền của Giám sát, đồng thời điều hành trên Google Sheet: thêm/đặt lại PIN người dùng, nhập tồn kho, thêm dự án, tạo thẻ trống, chốt lại SUM, đặt mốc cắt tồn kho, khóa kỳ kiểm kê và mở kỳ mới."),
        ],
        doc,
    )
    cur = add_simple_table_after(
        cur,
        ["Nhóm thao tác", "Chưa đăng nhập", "Nhân viên", "Giám sát", "Quản trị"],
        [
            ["Xem danh sách & thông tin thẻ (ẩn SUM)", "Có (chỉ xem)", "Có", "Có", "Có"],
            ["Nhập số đếm, chụp ảnh, đếm lần 2 thẻ người khác", "Không", "Có (1 lần/vòng)", "Có", "Có"],
            ["Xem số hệ thống (SUM), chênh lệch, Tổng quan & Xuất Excel", "Không", "Không (Đếm mù)", "Có", "Có"],
            ["Duyệt đếm lần 2, Duyệt / Điều chỉnh lệch, Gỡ thẻ, Đếm lại bất kỳ, In lại 1 thẻ", "Không", "Không", "Có", "Có"],
            ["Quản lý PIN, Nhập tồn kho, Chốt lại SUM, Khóa kỳ / Mở kỳ mới", "Không", "Không", "Không", "Có"],
        ],
        [2.7, 0.95, 1.0, 0.9, 0.95],
        doc=doc,
    )
    cur = add_two_images_after(
        cur,
        IMG_212 / "01_dang_nhap_mobile.png",
        "Hình 9: Hộp thoại đăng nhập bằng Tên tài khoản và mã PIN (≥ 6 số)",
        IMG_212 / "02_doi_pin_mobile.png",
        "Hình 10: Màn hình bắt buộc đổi mã PIN cá nhân ở lần đăng nhập đầu tiên",
        width_in=2.65,
        doc=doc,
    )
    cur = add_two_images_after(
        cur,
        IMG_212 / "03_trang_chu_chi_xem_mobile.png",
        "Hình 11: Màn hình Chưa đăng nhập (chế độ Chỉ xem, ẩn Tổng quan)",
        IMG_212 / "04_trang_chu_nhan_vien_mobile.png",
        "Hình 12: Màn hình Trang chủ Nhân viên kiểm kê (gọn nhẹ, ẩn Tổng quan)",
        width_in=2.65,
        doc=doc,
    )
    cur = add_image_with_caption(
        cur,
        IMG_212 / "08_trang_chu_giam_sat_mobile.png",
        "Hình 13: Màn hình Trang chủ Giám sát với khối Mở Bảng Tổng quan",
        width_in=2.8,
        doc=doc,
    )

    # 4.1 Danh sách thẻ — Xóa đoạn 4 cột cũ tránh trùng lặp
    for old_prefix in (
        "Danh sách thẻ có ô tìm theo mã thẻ",
        "Thẻ: mã thẻ, có chấm màu báo trạng thái",
        "Vị trí, Mã / Tên:",
        "SL: số đã đếm;",
    ):
        try:
            remove_element(find_para(doc, old_prefix)._p)
        except ValueError:
            pass
    p_41_end = find_para(doc, "Nút ← Danh sách dự án để quay lại.")
    cur = add_bullets_after(
        p_41_end._p,
        [
            ("Hiển thị 2 dòng gọn gàng: ", "Dòng trên hiện chấm trạng thái (xanh: đã gán hàng, cam: thẻ trống), mã thẻ, vị trí kệ và số đã đếm; dòng dưới hiện mã hàng và tên hàng (Giám sát thấy thêm số sổ sách HT và nhãn Khớp / Thừa / Thiếu hoặc tiến độ nhóm nhiều thẻ)."),
            ("Tự gom theo Dãy – Tầng: ", "Các thẻ chưa có vị trí được đưa lên đầu để dễ kiểm tra; các kệ còn lại gom theo từng tầng (Dãy 04 · Tầng A, Tầng B...). Chạm vào tiêu đề tầng để thu gọn lại khi đi kiểm theo tuyến."),
            ("Thanh tìm kiếm & lọc cố định trên cùng: ", "Ô tìm kiếm và các nút lọc (Chưa đếm, Lệch, Đếm lần 2...) luôn bám sát đỉnh màn hình khi cuộn, phân trang mượt 100 thẻ/lượt."),
        ],
        doc,
    )
    cur = add_image_with_caption(
        cur,
        IMG_212 / "05_danh_sach_the_mobile.png",
        "Hình 14: Danh sách thẻ 2 dòng gom theo Dãy – Tầng có thể thu gọn",
        width_in=2.8,
        doc=doc,
    )

    # 4.2 Trang một thẻ
    add_styled_row(t_tag_fields, ["‹ Thẻ trước / Thẻ sau ›", "Chuyển ngay sang thẻ kế tiếp theo đúng thứ tự danh sách mà không cần quay lại."])
    add_styled_row(t_tag_fields, ["🧮 Tính theo thùng / lẻ", "Nhập số thùng × quy cách + số lẻ, hoặc gõ thẳng phép tính (VD: 25*4+10, 12x6+3, (25+5)*4), hệ thống tự cộng ra tổng trước khi lưu."])
    add_styled_row(t_tag_fields, ["Thanh Lưu cố định dưới đáy", "Nút Lưu và Lưu & Tiếp › luôn nằm ở cạnh dưới để thao tác một tay bằng ngón cái, kèm tiếng bíp và rung nhẹ báo đã lưu."])
    add_styled_row(t_tag_fields, ["Đếm lần 2 theo NHÓM", "Khi tổng số đếm của cả nhóm (cùng Dự án + Vị trí + Mã hàng) lệch quá ngưỡng (trên 2% hoặc trên 1 đơn vị), mọi thẻ trong nhóm chuyển sang yêu cầu Đếm lần 2 và bắt buộc do người khác lần 1 đếm."])
    add_styled_row(t_tag_fields, ["Duyệt chênh lệch / Điều chỉnh & In lại thẻ", "Chỉ hiện với Giám sát / Quản trị: chọn 'Đã duyệt' hoặc 'Điều chỉnh' (kèm số điều chỉnh và lý do bắt buộc), hoặc bấm 'In lại 1 thẻ' khi thẻ giấy bị hỏng/mất."])
    add_styled_row(t_tag_fields, ["Đếm lại / Gỡ thẻ (bắt buộc lý do)", "Khi đổi số lượng, mã hàng hoặc vị trí trên thẻ đã đếm (hoặc bấm Gỡ thẻ), hệ thống yêu cầu nhập lý do bắt buộc và tự hủy trạng thái duyệt của cả nhóm để đảm bảo minh bạch."])
    add_styled_row(t_tag_fields, ["Chụp ảnh tự nén & phóng to", "Chụp ảnh hàng thực tế (tự nén gọn ≤ 1280px, lưu vào thư mục riêng trên Google Drive); chạm vào ảnh để xem phóng to ngay trên web."])
    add_styled_row(t_tag_fields, ["Xem các vị trí khác của mã hàng", "Chạm vào 1 dòng trong mục 'Các vị trí khác' để nhảy thẳng tới xem thẻ (nếu có 1 thẻ) hoặc danh sách các thẻ tại vị trí đó (không tự sửa tên vị trí của thẻ hiện tại)."])
    add_styled_row(t_tag_fields, ["Chế độ Hằng ngày / Kỳ kiểm kê", "Chân trang hiển thị rõ 'Kiểm đếm hằng ngày' (mặc định) hoặc 'Kỳ <tên kỳ> (Mở / Đã khóa)'. Khi Quản trị đã khóa sổ, toàn bộ nút Lưu / Đếm lại / Gỡ thẻ / Tải ảnh tự động khóa chỉ cho xem."])

    p_42_end = find_para(doc, "Lịch sử gần đây: các thay đổi của thẻ lấy từ sheet History")
    cur = add_two_images_after(
        p_42_end._p,
        IMG_212 / "06_chi_tiet_the_nv_mobile.png",
        "Hình 15: Trang chi tiết thẻ của Nhân viên (ẩn SUM, máy tính thùng/lẻ, thanh Lưu cố định)",
        IMG_212 / "09_chi_tiet_the_gs_duyet_mobile.png",
        "Hình 16: Trang chi tiết thẻ của Giám sát (hiện SUM, Đếm lần 2, Duyệt chênh lệch & In lại)",
        width_in=2.65,
        doc=doc,
    )

    # 4.3 Lưu tạm khi mất mạng (Offline)
    cur = insert_heading_after(cur, "4.3. Yên tâm kiểm kê khi kho yếu Wi-Fi / mất mạng", level=2, doc=doc)._p
    cur = add_bullets_after(
        cur,
        [
            ("Chuyển trang tức thì: ", "Mọi thao tác chuyển giữa Trang chủ, Danh sách thẻ, Chi tiết thẻ và Tổng quan diễn ra mượt mà ngay trên một trang."),
            ("Tự lưu tạm theo đúng tài khoản (tối đa 50 thẻ): ", "Khi góc kho mất mạng lúc bấm Lưu, dữ liệu được lưu an toàn ngay trên điện thoại (chịu được tắt/mở lại trình duyệt) và gắn chặt với tên người đang đăng nhập. Nếu có người khác đăng nhập cùng máy, hệ thống giữ riêng và báo 'N thẻ chờ của <tên>', tuyệt đối không gửi nhầm bằng tài khoản người khác."),
            ("Tự gửi lại & xử lý xung đột an toàn: ", "Khi có mạng trở lại, hệ thống tự đẩy số liệu lên Google Sheet. Nếu hai người sửa cùng một thẻ, Nhân viên chỉ thấy cảnh báo xung đột mà không bị lộ số của người kia; chỉ Giám sát được quyền xem so sánh và chọn giữ số cũ hay ghi đè số mới."),
        ],
        doc,
    )
    cur = add_callout_after(
        cur,
        "Lưu ý quan trọng khi mất mạng",
        "Không đăng xuất tài khoản khi trên màn hình vẫn đang báo còn 'N thẻ chờ đồng bộ'. Hãy di chuyển ra vùng có sóng Wi-Fi/4G và bấm đồng bộ xong trước khi đăng xuất.",
        kind="warn",
        doc=doc,
    )
    cur = add_image_with_caption(
        cur,
        IMG_212 / "07_hang_doi_offline_mobile.png",
        "Hình 17: Màn hình quản lý Hàng đợi Offline chờ đồng bộ khi có mạng trở lại",
        width_in=2.8,
        doc=doc,
    )

    # Mục 5 — Thẻ ngoài thực tế (khẳng định Thẻ giấy là dữ liệu chuẩn)
    update_section_5_paper_rule(doc)

    # Mục 6 & Mục 7 — Cập nhật 6.0 (Phân quyền menu + 4 bước cấp quyền), thay toàn bộ ảnh/nội dung cũ ở 6.2, 6.3, 6.4, 7
    add_auth_first_time_section(doc, is_it=False)
    update_print_qr_speed_tip(doc, is_it=False)
    cur = refresh_sections_6_and_7(doc, t_menu, is_it=False)

    # Mục 7.2 — Bảng Tổng quan trực tiếp trên Web
    cur = insert_heading_after(cur, "7.2. Bảng Tổng quan trực tiếp trên Web (dành cho Giám sát & Quản trị)", level=2, doc=doc)._p
    cur = add_bullets_after(
        cur,
        [
            ("Theo dõi tiến độ thời gian thực: ", "Xem toàn cảnh kiểm kê trên máy tính hoặc điện thoại, tự làm mới mỗi 60 giây (có nút Làm mới ngay) và lọc riêng theo từng dự án. Hiển thị rõ mã kỳ kiểm kê và mốc thời gian cập nhật."),
            ("Chỉ số tương tác có thể bấm trực tiếp: ", "Xem nhanh Tiến độ đếm, Tỷ lệ khớp (gồm cả nhóm tự duyệt trong ngưỡng), Tổng thiếu / Tổng thừa (bấm để lọc nhanh danh sách hàng lệch), Số thẻ cần đếm lần 2, Chờ Giám sát duyệt, Thẻ Ngoài invent và Cảnh báo thẻ trùng mã / sửa tay không rõ email."),
            ("Bản đồ dãy kệ trực quan: ", "Hiển thị tiến độ theo từng dãy – tầng (VD: 04-A, 04-B), có nút lọc 'Chỉ chưa xong' và bấm thẳng vào ô kệ để mở danh sách thẻ khu vực đó."),
            ("Năng suất & Xuất báo cáo Excel (.xlsx): ", "Xem biểu đồ lượt đếm 14 ngày, năng suất từng nhân viên, Top nhóm lệch lớn nhất và bấm 📥 Xuất Excel danh sách lệch (kèm cột Trạng thái duyệt) để báo cáo ngay."),
        ],
        doc,
    )
    cur = add_callout_after(
        cur,
        "Nguồn số liệu cần phân biệt",
        "Bảng Tổng quan trên Web là số liệu thời gian thực (có bộ nhớ đệm tối đa 45 giây để nhiều người xem cùng lúc không làm chậm Sheet). Tab 'Tổng quan' trên Google Sheet là ảnh chụp tại thời điểm bấm 'Làm mới Tổng quan + Đối soát' (có ghi rõ giờ chụp ở đầu bảng).",
        kind="tip",
        doc=doc,
    )
    cur = add_image_with_caption(
        cur,
        IMG_212 / "10_dashboard_desktop.png",
        "Hình 18: Bảng Tổng quan trực tiếp cho Giám sát trên máy tính (Bento Grid, Bản đồ dãy kệ, Top lệch & Xuất Excel)",
        width_in=6.2,
        doc=doc,
    )

    # Mục 9 — Cơ chế giúp số liệu đáng tin
    p_9_end = find_para(doc, "Tự sửa #ERROR!: hệ thống dò dấu ngăn công thức")
    cur = add_bullets_after(
        p_9_end._p,
        [
            ("Đếm mù tuyệt đối & kiểm tra theo nhóm: ", "Nhân viên không thấy số tồn hệ thống, không thấy số đếm lần 1 của người khác và chỉ ghi 1 lần mỗi vòng. Nhóm nhiều thẻ ở cùng vị trí chỉ so tổng cả nhóm với SUM nhóm, tránh báo lệch oan khi mới đếm dở."),
            ("Quy trình Đếm lần 2 & Duyệt chênh lệch khép kín: ", "Lệch quá ngưỡng tự yêu cầu người khác đếm lần 2; vào ngưỡng thì tự duyệt, còn lệch chuyển Giám sát duyệt hoặc điều chỉnh kèm lý do bắt buộc. Nếu ai sửa lại 1 thẻ trong nhóm đã duyệt, cả nhóm tự hủy duyệt."),
            ("Kiểm soát tồn kho & ngoại lệ chặt chẽ: ", "Phát hiện tự động hàng 'Ngoài invent', 'Sai vị trí so với invent', 'Invent đổi sau khi kiểm' và báo cáo lỗi từng dòng trước khi nạp tồn kho."),
            ("Khóa kỳ & sao lưu an toàn: ", "Khi khóa kỳ, hệ thống tự sao lưu 1 bản vào Drive và chặn toàn bộ chỉnh sửa kể cả sửa tay trực tiếp trên Sheet."),
            ("5 điều kiện vận hành bắt buộc: ", "(1) Chỉ chia sẻ file Google Sheet cho Quản trị viên; (2) Đổi PIN cá nhân ở lần đăng nhập đầu tiên; (3) Sao lưu trước khi khóa kỳ/mở kỳ mới; (4) Không xóa cấu hình khóa bảo mật trong Apps Script; (5) Không đổi mã viết tắt dự án sau khi đã in thẻ QR."),
        ],
        doc,
    )
    cur = add_image_with_caption(
        cur,
        IMG_V31 / "image25.png",
        "Hình 19: Sơ đồ quy trình hoạt động tổng thể của Hệ thống Thẻ Kiểm Đếm QR",
        width_in=6.2,
        doc=doc,
    )

    # Mục 10 — Quy trình từ đầu đến cuối
    p_10_1 = find_para(doc, "Cài đặt: chạy Bảo trì → Cài đặt / Làm mới giao diện một lần.")
    add_bullets_after(
        p_10_1._p,
        [
            ("Đăng ký file & Cấp mã PIN nhân sự: ", "Quản trị chạy 'Đăng ký file vào ALLOWED_SHEETS', 'Chạy Migrate dữ liệu an toàn', sau đó dùng 'Thêm / đặt lại PIN người dùng' để cấp tài khoản (Nhân viên / Giám sát / Quản trị) và chạy 'Ẩn & khóa bảo vệ sheet Người dùng'."),
            ("Đặt mốc cắt tồn kho (Cut-off): ", "Chạy 'Kỳ kiểm kê → Đặt mốc cắt tồn kho' trước khi nạp dữ liệu tồn kho chính thức."),
        ],
        doc,
    )
    p_10_kk = find_para(doc, "Kiểm kê: quét QR,")
    p_10_kk.text = ""
    r_kk1 = p_10_kk.add_run("Kiểm kê: ")
    r_kk1.bold = True
    p_10_kk.add_run("đăng nhập Tên + PIN (đổi PIN cá nhân ở lần đầu), đối chiếu thông tin thẻ giấy tại pallet, quét QR kiểm tra trên web rồi đếm thực tế và bấm Lưu. Hệ thống tự ghi nhận người đếm và tính tổng theo nhóm.")
    p_10_end = find_para(doc, "Đối soát: làm mới Tổng quan và Đối soát, xử lý các thẻ lệch.")
    add_bullets_after(
        p_10_end._p,
        [
            ("Đếm lần 2 & Duyệt chênh lệch: ", "Nhân viên khác thực hiện đếm lần 2 cho các nhóm lệch vượt ngưỡng; Giám sát theo dõi Bảng Tổng quan trực tiếp, duyệt/điều chỉnh chênh lệch kèm lý do và xuất báo cáo Excel."),
            ("Khóa kỳ kiểm kê & Sao lưu: ", "Khi hoàn tất đợt kiểm kê, Quản trị chạy 'Kỳ kiểm kê → Khóa kỳ kiểm kê & Sao lưu' để chốt sổ vĩnh viễn và lưu bản sao vào Drive."),
        ],
        doc,
    )

    # Mục 11 — Lưu ý & Xử lý sự cố
    p_11_calc = find_para(doc, "Số lượng nhập là kết quả cuối")
    p_11_calc.text = ""
    r_c1 = p_11_calc.add_run("Nhập số lượng & tính thùng/lẻ: ")
    r_c1.bold = True
    p_11_calc.add_run("Trên web có sẵn công cụ tính thùng × quy cách + lẻ hoặc gõ thẳng phép tính (VD: 25*4+10, 12x6+3, (25+5)*4), hệ thống tự tính ra kết quả cuối trước khi lưu. Nếu Quản trị sửa trực tiếp trong Google Sheet thì gõ đúng con số kết quả (VD: 92).")

    for err_row in [
        ["Báo 'Sai Tên tài khoản, mã PIN hoặc tài khoản đã ngừng hoạt động.'", "Gõ sai tên/PIN, tài khoản đang ở trạng thái Ngừng hoặc bị gõ chữ rõ trực tiếp vào Sheet.", "Kiểm tra lại đúng Tên + PIN; nếu quên, nhờ Quản trị chạy 'Thêm / đặt lại PIN người dùng'."],
        ["Báo tài khoản bị tạm khóa 10 phút", "Nhập sai mã PIN liên tiếp 5 lần.", "Chờ đủ 10 phút rồi đăng nhập lại, hoặc nhờ Quản trị đặt lại PIN mới."],
        ["Báo 'Phiên hết hạn, nhập lại PIN.'", "Hết thời hạn phiên 12 giờ, không thao tác quá 30 phút, hoặc tài khoản vừa đổi PIN trên máy khác.", "Đăng nhập lại bằng Tên + PIN hiện tại."],
        ["Báo 'Kỳ kiểm kê đã khóa, không thể chỉnh sửa.'", "Quản trị đã chốt sổ và khóa kỳ kiểm kê hiện tại.", "Chỉ xem dữ liệu; nếu cần kiểm kê đợt tiếp theo, Quản trị chạy 'Mở kỳ kiểm kê mới'."],
        ["Báo 'Hệ thống đang bận, vui lòng thử lại sau vài giây.'", "Nhiều người bấm Lưu cùng một thời điểm.", "Web tự thử lại 2 lần; nếu vẫn báo, chờ 3–5 giây rồi bấm Lưu lại."],
        ["Báo 'Xung đột dữ liệu' khi lưu thẻ", "Có người khác vừa cập nhật thẻ này trước bạn.", "Nhân viên tải lại thẻ để xem trạng thái mới; Giám sát có thể chọn giữ số cũ hoặc ghi đè số mới."],
        ["Báo 'N thẻ chờ đồng bộ' (hoặc 'N thẻ chờ của <tên>')", "Điện thoại mất mạng lúc bấm Lưu (hoặc có thẻ lưu tạm của tài khoản trước trên cùng máy).", "Di chuyển ra vùng có Wi-Fi/4G, đăng nhập đúng tài khoản sở hữu thẻ chờ và bấm đồng bộ."],
        ["Báo 'File dữ liệu không nằm trong danh sách được phép truy cập.'", "Mở nhầm link cũ hoặc file Sheet mới chưa đăng ký.", "Quét lại đúng QR của kỳ hiện tại; Quản trị chạy 'Đăng ký file vào ALLOWED_SHEETS'."],
        ["Ảnh chụp báo quá lớn hoặc không tải lên được", "Ảnh vượt giới hạn 2MB sau nén hoặc mạng yếu.", "Chụp lại với độ sáng rõ, kiểm tra kết nối mạng (web tự nén ảnh xuống ≤ 1280px)."],
        ["Báo 'Tải lại để cập nhật' hoặc chưa thấy giao diện mới", "Ứng dụng vừa có bản cập nhật mới trên máy chủ.", "Bấm nút tải lại (hoặc kéo làm mới trên điện thoại / Ctrl+Shift+R trên máy tính)."],
    ]:
        add_styled_row(t_err, err_row)

    # Bỏ Phụ lục code .gs khỏi Bản Quản lý (để dành cho Bản Kỹ thuật IT)
    try:
        p_app_h = find_para(doc, "Phụ lục: Các hàm trong file .gs")
        body_children = list(doc.element.body)
        idx = body_children.index(p_app_h._p)
        for el in body_children[idx:]:
            if not el.tag.endswith("sectPr"):
                remove_element(el)
    except ValueError:
        pass

    # Làm sạch cụm "phiên bản cũ" còn sót từ bản nền
    try:
        p_leg = find_para(doc, "Dành cho các file nâng cấp từ phiên bản cũ")
        p_leg.text = "Dành cho các file trước đây dùng chung một sheet Tags duy nhất. Hệ thống sẽ tự phân loại và chuyển toàn bộ thẻ sang từng sheet Tags theo dự án."
    except ValueError:
        pass

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_EXEC))
    print(f"WROTE: {OUT_EXEC}")


# =============================================================================
# BẢN 2: KỸ THUẬT IT (ĐẦY ĐỦ 11 MỤC + PHỤ LỤC KỸ THUẬT CHI TIẾT 2.1.2)
# =============================================================================
def build_it_full():
    doc = docx.Document(str(V2_PATH))
    t0 = doc.tables[0]
    t_sheets = doc.tables[2]
    t_tag_fields = doc.tables[6]
    t_menu = doc.tables[12]
    t_err = doc.tables[15]

    # Banner thông tin tài liệu trang đầu (không ghi số phiên bản)
    p_ver = t0.rows[0].cells[0].add_paragraph()
    apply_spacing(p_ver, before_pt=4, after_pt=0, line_mult=1.2)
    rv = p_ver.add_run(
        f"Tài liệu Kỹ thuật IT / Quản trị hệ thống · Cập nhật: {UPDATED_DATE} · "
        f"Phụ trách: <TÊN_PHỤ_TRÁCH> (<LIÊN_HỆ>)\n"
        "Kiến trúc FE (Static PWA ES Modules trên Netlify, CSP chặt) + BE (Google Apps Script Web App doPost, "
        "HMAC-SHA256 + PIN_PEPPER, token mang pv, đếm mù ở BE, máy trạng thái nhóm evaluateGroupPure_, chống Formula Injection)."
    )
    rv.font.size = Pt(9.5)
    rv.italic = True
    rv.font.color.rgb = RGBColor(0x1E, 0x40, 0xAF)

    # Mục 2 — 3 sheet hệ thống mới
    add_styled_row(
        t_sheets,
        [
            "Cấu hình",
            "Hệ thống",
            "16 khóa DEFAULT_CONFIG_ROWS (period_code, period_start, period_status, cutoff_time, tol_pct, tol_abs, max_print, max_create, max_qty, allow_decimal, pin_min_length, token_ttl_hours, dash_cache_sec, debug, qr_mode).",
        ],
    )
    add_styled_row(
        t_sheets,
        [
            "Người dùng",
            "Hệ thống (bảo mật)",
            "7 cột USER_HEADERS: Tên | Salt (16 hex) | PIN băm (h2:HMAC-SHA256 với PIN_PEPPER) | Vai trò (COUNTER/SUPERVISOR/ADMIN) | Trạng thái (Hoạt động/Ngừng) | Bắt buộc đổi PIN | Email. Bị ẩn & khóa qua protectUsersSheetMenu().",
        ],
    )
    add_styled_row(
        t_sheets,
        [
            "Nhật ký bảo mật",
            "Hệ thống",
            "5 cột: Thời gian | Sự kiện | Tài khoản | Chi tiết | Thiết bị. Ghi qua logSecurity_() có throttle (≤ 1 dòng/sự kiện/tài khoản/phút, ≤ 200 dòng/giờ).",
        ],
    )

    # Mục 4 — Giao diện web (FE + BE contract)
    p_41 = find_para(doc, "4.1. Chọn dự án và danh sách thẻ")
    prev_41 = p_41._p.getprevious()
    cur = insert_heading_after(
        prev_41,
        "4.0. Xác thực Tên + PIN, Token HMAC, Phân quyền & Đếm mù ở BE",
        level=2,
        doc=doc,
    )._p
    cur = add_bullets_after(
        cur,
        [
            ("Xác thực & Băm PIN (BE): ", "login(name, pin) bắt buộc cả tên và PIN ≥ 6 số; băm bằng HMAC-SHA256(salt + ':' + pin, PIN_PEPPER) (PIN_PEPPER lưu ScriptProperties, không nằm trong Sheet), so sánh hằng thời gian. Luôn chạy băm giả cho tài khoản không tồn tại để chống dò qua thời gian. Chặn PIN yếu (lặp, liên tiếp, blocklist phổ biến, ngày sinh ddmmyy)."),
            ("Token phiên HMAC-SHA256: ", "Payload {name, role, sid, pv, iat, exp} ký bằng TOKEN_HMAC_SECRET (ScriptProperties). pv = 8 ký tự cuối hash PIN nên đổi/đặt lại PIN lập tức vô hiệu mọi token cũ. Thời hạn 12 giờ; FE lưu token ở sessionStorage + tự đăng xuất sau 30 phút không thao tác (IDLE_TIMEOUT_MIN)."),
            ("Giới hạn thử sai: ", "Khóa 10 phút sau 5 lần sai/tài khoản (nguyên tử dưới LockService); bộ đếm toàn cục cố định 60 lần sai/10 phút (ScriptCache, không giữ Lock) chỉ chặn tài khoản không tồn tại hoặc đang có lượt sai."),
            ("Chế độ Chỉ xem & Đếm mù tuyệt đối ở BE: ", "PUBLIC_FNS (getProjectList, getTagList, getTag, codeLocations, getLocations) cho phép gọi không cần token ở chế độ chỉ xem nhưng đi qua clean_() lọc bỏ toàn bộ qty_system, qty_invent, variance, status, flag, count2_state, approval_status, qty_count2 người khác. COUNTER bị giới hạn 1 lượt ghi/thẻ/vòng (rcdone_/c2done_) và nhận thông báo trung tính 'Đã ghi nhận'."),
            ("Ma trận quyền PERMISSIONS (1 nguồn): ", "BE giữ PERMISSIONS (3 vai trò COUNTER / SUPERVISOR / ADMIN) và trả danh sách permissions trong phản hồi login/changePin để FE đồng bộ ẩn/hiện nút."),
        ],
        doc,
    )
    cur = add_two_images_after(
        cur,
        IMG_212 / "01_dang_nhap_mobile.png",
        "Hình 9: Modal đăng nhập Tên + PIN (#loginBox)",
        IMG_212 / "02_doi_pin_mobile.png",
        "Hình 10: Modal bắt buộc đổi PIN lần đầu (changePin trả token pv mới)",
        width_in=2.65,
        doc=doc,
    )
    cur = add_two_images_after(
        cur,
        IMG_212 / "03_trang_chu_chi_xem_mobile.png",
        "Hình 11: Trang chủ chế độ Chỉ xem (không token, PUBLIC_FNS đếm mù)",
        IMG_212 / "04_trang_chu_nhan_vien_mobile.png",
        "Hình 12: Trang chủ COUNTER (ẩn Dashboard & #bossHero)",
        width_in=2.65,
        doc=doc,
    )
    cur = add_image_with_caption(
        cur,
        IMG_212 / "08_trang_chu_giam_sat_mobile.png",
        "Hình 13: Trang chủ SUPERVISOR / ADMIN với khối Mở Bảng Tổng quan",
        width_in=2.8,
        doc=doc,
    )

    # 4.1 Danh sách thẻ
    for old_prefix in (
        "Danh sách thẻ có ô tìm theo mã thẻ",
        "Thẻ: mã thẻ, có chấm màu báo trạng thái",
        "Vị trí, Mã / Tên:",
        "SL: số đã đếm;",
    ):
        try:
            remove_element(find_para(doc, old_prefix)._p)
        except ValueError:
            pass
    p_41_end = find_para(doc, "Nút ← Danh sách dự án để quay lại.")
    cur = add_bullets_after(
        p_41_end._p,
        [
            ("js/views/list.js: ", "Hiển thị thẻ 2 dòng, gom nhóm theo 'Chưa có vị trí' (lên đầu) và Dãy – Tầng (Accordion thu gọn), phân trang 100 thẻ/lượt, Sticky Filter Bar, cache SWR gắn khóa theo user+role (tự xóa toàn bộ qua clearUserCache khi đăng xuất/đổi vai trò)."),
            ("getTagListV2_(proj): ", "BE đọc sheet Tags 1 lần, tính trạng thái nhóm qua evaluateGroupPure_() và lọc trường nhạy cảm qua clean_() trước khi trả JSON."),
        ],
        doc,
    )
    cur = add_image_with_caption(
        cur,
        IMG_212 / "05_danh_sach_the_mobile.png",
        "Hình 14: Danh sách thẻ 2 dòng gom Dãy – Tầng (js/views/list.js)",
        width_in=2.8,
        doc=doc,
    )

    # 4.2 Trang một thẻ
    add_styled_row(t_tag_fields, ["evalQtyExpression (js/core.js)", "Parser toán học thuần (recursive-descent) hỗ trợ + - * / x × () và số phẩy; KHÔNG dùng eval/Function để tương thích CSP script-src 'self'."])
    add_styled_row(t_tag_fields, ["classifySaveAction_ (BE)", "Server tự phân loại SỬA / CHUYỂN VỊ TRÍ / ĐẾM LẠI / GỠ THẺ dựa trên thay đổi thực tế (đổi qty_counted, item_code hoặc location trên thẻ đã đếm = ĐẾM LẠI bắt buộc reason), bỏ qua p.action giả mạo từ client."])
    add_styled_row(t_tag_fields, ["evaluateGroupPure_ (BE)", "Máy trạng thái theo nhóm (Dự án + normLoc_(location) + item_code): Chưa đủ thẻ → Khớp / AUTO_OK → Chờ đếm lần 2 → Chờ Giám sát duyệt → Đã duyệt / Điều chỉnh (bắt buộc adjusted_qty)."])
    add_styled_row(t_tag_fields, ["resetGroupApprovalInMem_ (BE)", "Khi bất kỳ thẻ nào trong nhóm bị sửa qty_counted/item_code/location hoặc GỠ THẺ, xóa approval_status, approved_by, approval_reason, qty_count2, count2_by của MỌI thẻ cùng nhóm và ghi History."])
    add_styled_row(t_tag_fields, ["uploadPhoto / getPhoto (BE)", "FE nén ảnh ≤ 1280px JPEG 0.7; BE kiểm tra magic bytes JPEG ≤ 2MB, xóa ảnh cũ (setTrashed) sau khi ghi mới; getPhoto xác minh file nằm trong CFG.PHOTO_FOLDER trả dataUri."])

    p_42_end = find_para(doc, "Lịch sử gần đây: các thay đổi của thẻ lấy từ sheet History")
    cur = add_two_images_after(
        p_42_end._p,
        IMG_212 / "06_chi_tiet_the_nv_mobile.png",
        "Hình 15: Chi tiết thẻ COUNTER (read/write, ẩn SUM & trạng thái nhóm)",
        IMG_212 / "09_chi_tiet_the_gs_duyet_mobile.png",
        "Hình 16: Chi tiết thẻ SUPERVISOR (SUM, Đếm lần 2, approveDiff, reprintTag)",
        width_in=2.65,
        doc=doc,
    )

    # 4.3 Kiến trúc FE, PWA, CSP & Offline Queue
    cur = insert_heading_after(cur, "4.3. Kiến trúc ES Modules, SPA, CSP, Service Worker & Offline Queue", level=2, doc=doc)._p
    cur = add_bullets_after(
        cur,
        [
            ("Cấu trúc FE tĩnh (Netlify): ", "Gồm index.html, index.css, sw.js, manifest.json, js/{config.js, core.js, store.js, api.js, ui.js, app.js}, js/views/{home, list, tag, dash}.js và thư viện nội bộ (js/vendor/xlsx.full.min.js, html5-qrcode.min.js). Lệnh build Netlify: node tools/gen-config.mjs sinh js/config.js từ biến môi trường API_URL."),
            ("CSP & Header bảo mật (netlify.toml): ", "script-src 'self' (không dùng unsafe-eval), connect-src chỉ cho phép script.google.com và script.googleusercontent.com, X-Frame-Options: DENY, Permissions-Policy: camera=(self), Cache-Control: no-cache cho /sw.js."),
            ("Service Worker (sw.js): ", "Precache toàn bộ tài nguyên tĩnh bằng Promise.allSettled, chiến lược network-first chỉ cho GET cùng origin (tuyệt đối không cache POST / API), tự xóa bộ nhớ đệm cũ khi cập nhật."),
            ("Hàng đợi Offline (partitionOfflineQueue): ", "Tối đa 50 thẻ trong localStorage, mỗi mục gắn {userName, sheetId, p, at}. Chỉ đồng bộ mục khớp user + sheetId hiện tại; tự thử lại tối đa 2 lần khi BE báo 'Hệ thống đang bận'. Conflict chỉ cho phép forceOverwrite khi can('approve_diff')."),
        ],
        doc,
    )
    cur = add_image_with_caption(
        cur,
        IMG_212 / "07_hang_doi_offline_mobile.png",
        "Hình 17: Modal Hàng đợi Offline (#syncModal) tách theo userName + sheetId",
        width_in=2.8,
        doc=doc,
    )

    # Mục 5 — Thẻ ngoài thực tế
    update_section_5_paper_rule(doc)

    # Mục 6 & Mục 7 — Cập nhật 6.0 + thay toàn bộ ảnh/nội dung cũ ở 6.2, 6.3, 6.4, 7
    add_auth_first_time_section(doc, is_it=True)
    update_print_qr_speed_tip(doc, is_it=True)
    cur = refresh_sections_6_and_7(doc, t_menu, is_it=True)

    # Mục 7.2 — Dashboard Web
    cur = insert_heading_after(cur, "7.2. Dashboard Web (js/views/dash.js + getDashboard / getDashboardDiffs)", level=2, doc=doc)._p
    cur = add_bullets_after(
        cur,
        [
            ("Cache & Giới hạn ScriptCache: ", "getDashboard(proj, forceRefresh) cache theo dung lượng byte UTF-8 thực (< 98KB) trong dash_cache_sec (mặc định 45 giây). Khi danh sách diffs > 300 dòng, tự rút gọn (diffsTruncated: true) và FE gọi getDashboardDiffs(proj) khi bấm Xuất Excel."),
            ("Chỉ số & Xuất Excel an toàn: ", "Tách AUTO_OK (đã duyệt tự động trong ngưỡng) vào tỷ lệ khớp; hiển thị dupTagIds, pendingApproval, unknownManualEdits. exportExcel dùng SheetJS nội bộ + sanitizeXlsxWorksheet() ép mọi ô chuỗi sang t:'s' (xóa f) và safeCsvCell() chống Formula Injection."),
        ],
        doc,
    )
    cur = add_image_with_caption(
        cur,
        IMG_212 / "10_dashboard_desktop.png",
        "Hình 18: Dashboard Desktop (Bento Grid, Donut SVG, Rack Heatmap, Xuất Excel SheetJS)",
        width_in=6.2,
        doc=doc,
    )

    # Mục 9 — Cơ chế tin cậy & Chống Formula Injection
    p_9_end = find_para(doc, "Tự sửa #ERROR!: hệ thống dò dấu ngăn công thức")
    cur = add_bullets_after(
        p_9_end._p,
        [
            ("Chống Formula Injection 2 chiều: ", "Mọi lệnh ghi chuỗi vào Sheet đi qua setValuesSafe_() / setValueSafe_() (tiền tố hóa ' với chuỗi bắt đầu bằng = + - @ \\t \\r, kể cả trên ô định dạng '@'). scanFormulas_() quét toàn bộ file và báo FAIL trong 'Kiểm tra hệ thống' nếu có công thức ngoài danh sách cho phép."),
            ("Hiệu năng & Không lồng khóa: ", "Mỗi request đọc sheet Tags tối đa 1 lần trong bộ nhớ, cập nhật dòng trong bộ nhớ và chỉ ghi các dòng thuộc nhóm bị ảnh hưởng. Tách rõ hàm *_Unlocked_ để không bao giờ gọi acquireScriptLock_() lồng nhau. Không giữ LockService khi chạy UrlFetchApp/Drive."),
            ("onEditTags_ khi kỳ đã khóa: ", "Tự khôi phục e.oldValue (hoặc clearContent() nếu ô vốn trống) và ghi cảnh báo vào History khi có chỉnh sửa tay trái phép."),
        ],
        doc,
    )
    cur = add_image_with_caption(
        cur,
        IMG_V31 / "image25.png",
        "Hình 19: Sơ đồ luồng vận hành & dữ liệu FE (Netlify PWA) ↔ Apps Script API ↔ Google Sheet / Drive",
        width_in=6.2,
        doc=doc,
    )

    # Mục 11 — Bổ sung lỗi kỹ thuật vào bảng sự cố
    for err_row in [
        ["doPost báo 'File dữ liệu không nằm trong danh sách được phép truy cập.'", "sheetId không có trong ScriptProperties.ALLOWED_SHEETS.", "Chạy menu 'Đăng ký file vào ALLOWED_SHEETS' (hoặc kiểm tra tham số ?p= trên URL)."],
        ["doPost báo lỗi chưa khởi tạo khóa bảo mật", "Thiếu PIN_PEPPER hoặc TOKEN_HMAC_SECRET trong ScriptProperties (thường gặp khi nhân bản file).", "Chạy menu 'Chạy Migrate dữ liệu an toàn' để khởi tạo, sau đó khôi phục PIN_PEPPER hoặc cấp lại PIN."],
        ["Lỗi CSP trên console hoặc nút Lưu báo số lượng không hợp lệ", "Trình duyệt còn lưu cache Service Worker cũ.", "Xóa cache trình duyệt / tải lại trang 2 lần để nạp bản mới (evalQtyExpression đã bỏ Function())."],
        ["Kiểm tra hệ thống báo FAIL ở mục scanFormulas_()", "Phát hiện công thức lạ ngoài danh sách cho phép (Tags/In_QR).", "Kiểm tra danh sách ô được báo và chạy 'Chạy Migrate dữ liệu an toàn' để backfill safeText_."],
    ]:
        add_styled_row(t_err, err_row)

    # Phụ lục kỹ thuật 2.1.2 (thay thế / mở rộng cuối tài liệu)
    body_last = doc.element.body[-2] if doc.element.body[-1].tag.endswith("sectPr") else doc.element.body[-1]
    cur = insert_heading_after(body_last, "Phụ lục Kỹ thuật — API, Cấu hình, Triển khai & Khôi phục", level=1, doc=doc)._p

    cur = insert_heading_after(cur, "A. Danh mục 19 hàm API doPost", level=2, doc=doc)._p
    cur = add_simple_table_after(
        cur,
        ["Hàm (fn)", "Quyền", "Mô tả ngắn & Cờ phản hồi"],
        [
            ["ping, login", "Công khai", "ping → {ok, app, period, periodStatus}; login(name, pin) → {token, name, role, permissions, mustChangePin}."],
            ["getProjectList, getTagList, getTag, codeLocations, getLocations", "Công khai (chỉ xem đếm mù) / Đăng nhập", "Không token hoặc COUNTER: lọc qua clean_(). SUPERVISOR/ADMIN: trả đầy đủ."],
            ["changePin", "Đã đăng nhập", "changePin(oldPin, newPin) → trả token mới mang pv mới, vô hiệu token cũ."],
            ["lookupItem", "Đã đăng nhập", "Đếm mù chỉ trả {found, name, others (ẩn qty)}."],
            ["saveTag", "save_tag (+ quyền hành động)", "Bắt buộc gửi khóa kiểm tra đồng thời (updated_at) để chống ghi đè (conflict:true). COUNTER nhận 'Đã ghi nhận'."],
            ["saveCount2, approveDiff", "count2_other / approve_count2 / approve_diff", "saveCount2 chặn trùng count1_by & ghi lặp; approveDiff bắt buộc reason (+ adjusted_qty khi 'Điều chỉnh')."],
            ["uploadPhoto, getPhoto", "upload_photo / Đã đăng nhập", "JPEG ≤ 2MB, lưu riêng trong CFG.PHOTO_FOLDER, xóa ảnh cũ."],
            ["getDashboard, getDashboardDiffs", "view_dashboard / export_excel", "Cache < 98KB / 45s; rút gọn > 300 dòng (diffsTruncated:true)."],
            ["reprintTag, systemDiag", "reprint_tag / system_diag", "In lại 1 thẻ (reason ≤ 300 ký tự) / Chẩn đoán hệ thống (ADMIN)."],
        ],
        [2.0, 1.5, 3.0],
        doc=doc,
    )

    cur = insert_heading_after(cur, "B. Bảng 7 khóa nghiệp vụ trên sheet Cấu hình (DEFAULT_CONFIG_ROWS)", level=2, doc=doc)._p
    cur = add_simple_table_after(
        cur,
        ["Khóa cấu hình", "Mặc định", "Ý nghĩa"],
        [
            ["work_mode", "Hằng ngày", "Chế độ hoạt động: Hằng ngày (mặc định) hoặc Kỳ kiểm kê toàn kho."],
            ["period_code", "(trống)", "Tên kỳ kiểm kê toàn kho (để trống khi chạy Hằng ngày; VD: KK-T12-2026)."],
            ["period_status", "Mở", "Trạng thái dữ liệu: Mở (cho phép nhập) hoặc Đã khóa (chốt sổ chỉ xem)."],
            ["cutoff_time", "(trống)", "Mốc cắt tồn kho (tự ghi khi bấm Bắt đầu kỳ kiểm kê toàn kho)."],
            ["tol_pct / tol_abs", "2 / 1", "Ngưỡng % và ngưỡng tối thiểu (đơn vị) kích hoạt đếm lần 2 theo nhóm."],
            ["qr_mode", "external", "external (in nhanh ~2–3 giây) hoặc drive_cache (lưu Drive 1 lần theo lô 20)."],
        ],
        [2.0, 1.3, 3.2],
        doc=doc,
    )

    cur = insert_heading_after(cur, "C. Triển khai, Kiểm thử & Khôi phục sự cố (khi đổi sheetId)", level=2, doc=doc)._p
    cur = add_bullets_after(
        cur,
        [
            ("Triển khai an toàn trên bản sao trước: ", "Tạo bản sao Sheet → dán backend/Code.gs & backend/appsscript.json → chạy runTests(), selfTestTextCells(), roundTripInjectionTest(), integrationTest(), loadTest() trong Apps Script Editor → tải lại Sheet chạy 'Đăng ký file vào ALLOWED_SHEETS' và 'Chạy Migrate dữ liệu an toàn' → sao lưu PIN_PEPPER từ ScriptProperties → Triển khai bản cập nhật Web App (giữ nguyên URL /exec cũ)."),
            ("Kiểm thử FE cục bộ: ", "Chạy node --test tests/*.test.mjs (19/19 test đơn vị & contract test kiểm tra đếm mù COUNTER, parser số lượng CSP, chống Formula Injection CSV/XLSX, hàng đợi offline, phân quyền)."),
            ("Khôi phục khi mất file gốc (đổi sheetId): ", "Bản sao Google Sheet có sheetId mới và KHÔNG mang theo ScriptProperties (PIN_PEPPER, TOKEN_HMAC_SECRET, ALLOWED_SHEETS). Cần dán Code.gs → chạy 'Đăng ký file vào ALLOWED_SHEETS' → khôi phục PIN_PEPPER đã sao lưu (nếu mất PIN_PEPPER thì chạy Migrate tạo khóa mới và dùng 'Thêm / đặt lại PIN người dùng' cấp lại PIN). Thẻ QR cũ mang sheetId cũ cần in lại cho kỳ mới."),
        ],
        doc,
    )

    # Làm sạch cụm "phiên bản cũ" còn sót từ bản nền
    try:
        p_leg = find_para(doc, "Dành cho các file nâng cấp từ phiên bản cũ")
        p_leg.text = "Dành cho các file trước đây dùng chung một sheet Tags duy nhất. Hệ thống sẽ tự phân loại và chuyển toàn bộ thẻ sang từng sheet Tags theo dự án."
    except ValueError:
        pass

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_IT))
    print(f"WROTE: {OUT_IT}")


if __name__ == "__main__":
    build_executive_full()
    build_it_full()
