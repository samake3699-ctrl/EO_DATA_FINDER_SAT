"""Approved EO Data Finder report cover (page 1 of 3).

Draws ONLY the cover on an existing ReportLab canvas.
Does not call showPage() or save(), and requires no additional dependencies.

The visual structure follows the previously approved three-page report:
brand header; report title; selected-product panel; two-row metadata;
scientific notice; prepared-by block; institutional footer.
"""

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth


GREEN = HexColor("#124C3D")
GREEN_2 = HexColor("#247C60")
PALE = HexColor("#F0F7F3")
BORDER = HexColor("#D4E3D9")
MUTED = HexColor("#64756F")
TEXT = HexColor("#263E35")
AMBER = HexColor("#906015")
AMBER_BG = HexColor("#FFF6E7")
AMBER_BORDER = HexColor("#E8D19F")
WHITE = HexColor("#FFFFFF")
W, H = A4
LEFT, RIGHT = 66, W - 66
CONTENT_WIDTH = RIGHT - LEFT


def draw_cover(pdf, product_id, study_area, acquisition_date,
               report_id, generated_at, analysis_data):
    """Draw validated cover with dynamic identifiers and dates.

    Parameters follow generate_report_pdf() exactly. `analysis_data` can
    optionally include `product_type` and `product_display_name`.
    Author/course stay fixed by design; selected product metadata is dynamic.
    """
    product_type = str(analysis_data.get("product_type", "Sentinel-2 Level-2A"))
    product_display_name = analysis_data.get("product_display_name")
    if not product_display_name:
        location = str(study_area).split(",")[0].strip()
        location = location.replace(" pilot area", "").replace(" pilot footprint", "")
        product_display_name = f"{product_type}  |  {location} pilot footprint"

    def fill_rect(x, y, width, height, color, stroke_color=None, radius=0):
        pdf.setFillColor(color)
        if stroke_color is not None:
            pdf.setStrokeColor(stroke_color)
            pdf.setLineWidth(0.7)
        if radius:
            pdf.roundRect(x, y, width, height, radius,
                          fill=1, stroke=int(stroke_color is not None))
        else:
            pdf.rect(x, y, width, height,
                     fill=1, stroke=int(stroke_color is not None))

    def text(x, y, value, size=9, bold=False, color=TEXT):
        pdf.setFillColor(color)
        pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        pdf.drawString(x, y, str(value))

    def fit_text(x, y, value, max_width, size=9, min_size=5.1,
                 bold=False, color=TEXT):
        value = str(value)
        font = "Helvetica-Bold" if bold else "Helvetica"
        while size > min_size and stringWidth(value, font, size) > max_width:
            size -= 0.2
        if stringWidth(value, font, size) > max_width:
            raise ValueError(f"Cover field does not fit: {value[:45]}")
        text(x, y, value, size, bold, color)

    # --- Approved brand strip: geometry retained from the reference. ---
    fill_rect(42, H - 119, W - 84, 76, GREEN)

    # Satellite pictogram, vector only (not a pasted screenshot).
    pdf.saveState()
    pdf.translate(74, H - 82)
    pdf.setStrokeColor(WHITE)
    pdf.setLineWidth(1.05)
    pdf.circle(0, 0, 18, fill=0, stroke=1)
    pdf.saveState()
    pdf.rotate(31)
    pdf.ellipse(-21, -7, 21, 7, fill=0, stroke=1)
    pdf.restoreState()
    pdf.saveState()
    pdf.rotate(-24)
    pdf.roundRect(-3.4, -4.1, 6.8, 8.2, 1, fill=0, stroke=1)
    pdf.rect(-13, -5.3, 7.6, 10.6, fill=0, stroke=1)
    pdf.rect(5.4, -5.3, 7.6, 10.6, fill=0, stroke=1)
    pdf.line(-10, -5.3, -10, 5.3)
    pdf.line(9.2, -5.3, 9.2, 5.3)
    pdf.restoreState()
    pdf.restoreState()

    text(104, H - 78, "EO Data Finder", 20.0, True, WHITE)
    text(104, H - 96, "SATELLITE DATA SEARCH & ENVIRONMENTAL ANALYTICS", 7.1, False, WHITE)
    pdf.setFillColor(WHITE)
    pdf.setFont("Helvetica", 6.9)
    pdf.drawRightString(W - 51, H - 65, "EARTH OBSERVATION · DECISION SUPPORT")

    # --- Report title and subtitle. ---
    text(66, H - 195, "SENTINEL-2 · ENVIRONMENTAL INTELLIGENCE", 8.9, True, GREEN_2)
    text(66, H - 233, "Environmental", 34, True, GREEN)
    text(66, H - 269, "Analysis Report", 34, True, GREEN)
    text(66, H - 306,
         "Vegetation condition, rainfall anomaly, and experimental drought-risk",
         10.4, False, MUTED)
    text(66, H - 320,
         "assessment for a selected Earth observation product.",
         10.4, False, MUTED)

    # --- Product panel: SAME layout as reference, data supplied dynamically. ---
    panel_y = H - 430
    fill_rect(66, panel_y, CONTENT_WIDTH, 59, PALE)
    fill_rect(66, panel_y, 3.5, 59, GREEN_2)
    text(80, H - 388, "SELECTED PRODUCT", 7.8, True, MUTED)
    fit_text(80, H - 405, product_display_name, CONTENT_WIDTH - 28,
             11.6, 7.4, True, GREEN)
    fit_text(80, H - 422, f"Product ID: {product_id}", CONTENT_WIDTH - 29,
             7.2, 5.1, False, MUTED)

    # --- Metadata: 2 columns x 2 rows. ---
    x_left, x_right = 66, 301
    col_width = 220
    for y, lbl1, val1, lbl2, val2 in [
        (H - 468, "STUDY AREA", study_area, "ACQUISITION DATE", acquisition_date),
        (H - 519, "REPORT ID", report_id, "GENERATED", generated_at),
    ]:
        pdf.setStrokeColor(BORDER)
        pdf.setLineWidth(0.8)
        pdf.line(x_left, y, x_left + col_width, y)
        pdf.line(x_right, y, x_right + col_width, y)
        text(x_left, y - 16, lbl1, 7.2, True, MUTED)
        text(x_right, y - 16, lbl2, 7.2, True, MUTED)
        fit_text(x_left, y - 32, val1, col_width, 9.0, 7, True, TEXT)
        fit_text(x_right, y - 32, val2, col_width, 9.0, 7, True, TEXT)

    # --- Scientific disclaimer restored from approved cover. ---
    fill_rect(66, H - 618, 334, 24, AMBER_BG, AMBER_BORDER, 3)
    text(77, H - 610,
         "•  Experimental estimate — not an official drought warning",
         8.0, True, AMBER)

    # --- Prepared by (not the alternate ACADEMIC INFORMATION table). ---
    pdf.setStrokeColor(BORDER)
    pdf.setLineWidth(0.8)
    pdf.line(66, H - 653, RIGHT, H - 653)
    text(66, H - 674, "PREPARED BY", 8.2, True, MUTED)
    text(66, H - 698, "Adama SAMAKE", 15.0, True, GREEN)
    text(66, H - 720, "Academic group   /   M80-103CB-26", 10, True, TEXT)
    text(66, H - 738, "Course   /   Agile Software Development Methodologies",
         9.6, False, TEXT)
    text(66, H - 755, "Document type   /   Individual university project report · Sprint 5",
         9.0, False, MUTED)

    # --- Institutional footer with 01/03 page count. ---
    text(66, H - 776, "MOSCOW AVIATION INSTITUTE (MAI)", 9.0, True, GREEN)
    pdf.setFillColor(MUTED)
    pdf.setFont("Helvetica", 9.0)
    pdf.drawRightString(RIGHT, H - 776, "01 / 03")
