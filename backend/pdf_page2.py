"""Page 2 of the approved EO Data Finder PDF report.

This module draws only page 2. It does not call showPage() and does not
modify the cover, third page, or the application's scientific calculations.
"""

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth


GREEN = HexColor("#124C3D")
GREEN_2 = HexColor("#247C60")
PALE = HexColor("#F0F7F3")
PALE_LIGHT = HexColor("#F7FAF8")
BORDER = HexColor("#D4E3D9")
TEXT = HexColor("#263E35")
MUTED = HexColor("#617A70")
RED = HexColor("#B13B2D")
AMBER = HexColor("#906015")
AMBER_BG = HexColor("#FFF6E7")
WHITE = HexColor("#FFFFFF")
W, H = A4
LEFT, RIGHT = 42, W - 42
WIDTH = RIGHT - LEFT


def draw_page2(pdf, study_area, acquisition_date, report_id, generated_at, analysis_data):
    """Draw the complete, dynamic second page using the approved 6-section layout.

    Parameters supplied by the existing generate_report_pdf() function:
      - study_area, acquisition_date, report_id, generated_at: strings
      - analysis_data: dictionary with required keys:
          analysis_month, mean_ndvi, observed_rainfall_mm,
          rainfall_anomaly_pct, drought_risk
        Optional keys:
          reference_period (default 1991-2020),
          reference_mean_mm, product_type, rainfall_source
    """
    month = str(analysis_data["analysis_month"])
    ndvi = float(analysis_data["mean_ndvi"])
    rainfall = float(analysis_data["observed_rainfall_mm"])
    anomaly = float(analysis_data["rainfall_anomaly_pct"])
    risk = str(analysis_data["drought_risk"]).strip().upper()
    reference = str(analysis_data.get("reference_period", "1991-2020"))
    reference_mean = analysis_data.get("reference_mean_mm")
    product_type = str(analysis_data.get("product_type", "Sentinel-2 Level-2A"))
    source = str(analysis_data.get("rainfall_source", "CHIRPS v3 / pilot point"))
    month_name = month.rsplit(" ", 1)[0] if " " in month else month
    risk_color = {"HIGH": RED, "MODERATE": AMBER, "LOW": GREEN_2}.get(risk, GREEN)

    def fill_rect(x, y, width, height, color, stroke=None):
        pdf.setFillColor(color)
        if stroke is not None:
            pdf.setStrokeColor(stroke)
            pdf.setLineWidth(0.65)
        pdf.rect(x, y, width, height, fill=1, stroke=int(stroke is not None))

    def line(x1, y1, x2, y2, color=BORDER, width=0.7):
        pdf.setStrokeColor(color)
        pdf.setLineWidth(width)
        pdf.line(x1, y1, x2, y2)

    def text(x, y, value, size=8, font="Helvetica", color=TEXT):
        pdf.setFillColor(color)
        pdf.setFont(font, size)
        pdf.drawString(x, y, str(value))

    def fit_text(x, y, value, max_width, size=8, font="Helvetica-Bold", color=TEXT):
        value = str(value)
        while size > 5.4 and stringWidth(value, font, size) > max_width:
            size -= 0.25
        text(x, y, value, size=size, font=font, color=color)

    def paragraph(x, y, value, max_width, font_size=8.3, leading=11,
                  font="Helvetica", color=TEXT, max_lines=None):
        lines = simpleSplit(str(value), font, font_size, max_width)
        if max_lines is not None and len(lines) > max_lines:
            # Keep full text: reduce font size instead of truncating.
            while len(lines) > max_lines and font_size > 6.6:
                font_size -= 0.2
                leading = min(leading, font_size * 1.28)
                lines = simpleSplit(str(value), font, font_size, max_width)
        for item in lines:
            text(x, y, item, size=font_size, font=font, color=color)
            y -= leading
        return y

    def heading(number, title, y):
        text(LEFT, y, f"{number}  {title}", 10.1, "Helvetica-Bold", GREEN)
        line(LEFT, y - 6, RIGHT, y - 6)

    # HEADER: compact satellite icon, brand, report name and traceability.
    pdf.saveState()
    pdf.translate(52, 802)
    pdf.setStrokeColor(GREEN)
    pdf.setLineWidth(1.0)
    pdf.circle(0, 0, 9.5, stroke=1, fill=0)
    pdf.saveState()
    pdf.rotate(30)
    pdf.ellipse(-13, -4.5, 13, 4.5, fill=0, stroke=1)
    pdf.restoreState()
    pdf.rect(-2.2, -2.3, 4.4, 4.6, stroke=1, fill=0)
    pdf.rect(-7.3, -2.8, 3.2, 5.6, stroke=1, fill=0)
    pdf.rect(4.1, -2.8, 3.2, 5.6, stroke=1, fill=0)
    pdf.restoreState()
    text(66, 801, "EO Data Finder", 11.5, "Helvetica-Bold", GREEN)
    text(66, 790, "SATELLITE DATA SEARCH & ENVIRONMENTAL ANALYTICS", 5.7, color=MUTED)
    pdf.setFont("Helvetica-Bold", 11.2)
    pdf.setFillColor(GREEN)
    pdf.drawRightString(RIGHT, 801, "Environmental Analysis Report")
    pdf.setFont("Helvetica", 6.5)
    pdf.setFillColor(MUTED)
    pdf.drawRightString(RIGHT, 790, f"Report ID: {report_id}   |   Generated: {generated_at}")
    line(LEFT, 780, RIGHT, 780, GREEN, 1.0)

    # Top introductory panel, identical structural role as the approved PDF.
    fill_rect(LEFT, 725, WIDTH, 43, PALE, BORDER)
    intro = (
        "Executive product. This report summarizes the observed vegetation condition "
        "and rainfall situation for the selected Sentinel-2 product. The drought-risk "
        "level is an experimental, transparent rainfall-percentile indicator, "
        "not an official warning or validated forecast."
    )
    paragraph(LEFT + 10, 752, intro, WIDTH - 20, 8.0, 10.7, max_lines=3)

    # 01 - Analysis information (table in two balanced columns).
    heading("01", "Analysis information", 701)
    info_rows = [
        ("Study area", study_area, "Acquisition date", acquisition_date),
        ("Product", product_type, "Analysis month", month),
        ("Reference", source, "Baseline", reference),
    ]
    for i, (l1, v1, l2, v2) in enumerate(info_rows):
        y = 677 - 21 * i
        text(46, y, l1, 7.3, color=MUTED)
        fit_text(185, y, v1, 129, 8.0)
        text(327, y, l2, 7.3, color=MUTED)
        fit_text(439, y, v2, RIGHT - 439, 8.0)
        line(46, y - 8, RIGHT, y - 8)

    # 02 - Key environmental indicators (four original cards).
    heading("02", "Key environmental indicators", 611)
    gap = 5
    card_w = (WIDTH - gap * 3) / 4
    metrics = [
        ("MEAN NDVI", f"{ndvi:.4f}", "Vegetation index", GREEN_2),
        ("OBSERVED RAINFALL", f"{rainfall:.2f} mm", month, GREEN),
        ("RAINFALL ANOMALY", f"{anomaly:+.2f}%", f"Versus {reference}", RED if anomaly < 0 else GREEN_2),
        ("DROUGHT RISK", risk, "Rainfall P10/P20 rule", risk_color),
    ]
    for i, (label, value, caption, ink) in enumerate(metrics):
        x = LEFT + i * (card_w + gap)
        fill_rect(x, 521, card_w, 75, WHITE, BORDER)
        fill_rect(x, 593, card_w, 3, GREEN_2)
        fit_text(x + 9, 578, label, card_w - 17, 7.0, "Helvetica-Bold", MUTED)
        fit_text(x + 9, 548, value, card_w - 17, 15.0, "Helvetica-Bold", ink)
        fit_text(x + 9, 534, caption, card_w - 17, 7.2, "Helvetica", MUTED)

    # 03 - Executive summary; observation, comparison and scientific limitation.
    heading("03", "Executive summary", 505)
    fill_rect(LEFT, 410, WIDTH, 84, PALE_LIGHT, BORDER)
    if reference_mean is not None:
        comparison = (
            f"compared with a {reference} {month_name} average of "
            f"{float(reference_mean):.2f} mm (anomaly {anomaly:+.2f}%)."
        )
    else:
        comparison = f"representing a {anomaly:+.2f}% anomaly relative to {reference}."
    summary = (
        f"The selected product has a mean NDVI of {ndvi:.4f}. "
        f"{month} rainfall at the Sikasso CHIRPS pilot point was {rainfall:.2f} mm, "
        f"{comparison} Under the P10/P20 rules, the experimental "
        f"meteorological drought level is {risk}."
    )
    paragraph(LEFT + 12, 476, summary, WIDTH - 24, 8.2, 10.5, max_lines=4)
    fill_rect(LEFT + 10, 416, WIDTH - 20, 22, AMBER_BG)
    notice = (
        "Interpretation notice. The rainfall category uses CHIRPS only; "
        "Sentinel-2 NDVI is complementary vegetation evidence. "
        "A single observed month is not a forecast."
    )
    paragraph(LEFT + 16, 429, notice, WIDTH - 32, 7.3, 8.5, color=AMBER, max_lines=2)

    # 04 - Assessment scope, same three columns and quality strip.
    heading("04", "Assessment scope", 394)
    card_gap = 7
    scope_w = (WIDTH - 2 * card_gap) / 3
    scope = [
        ("VEGETATION", "NDVI derived from selected Sentinel-2 surface reflectance bands B04 and B08."),
        ("RAINFALL", "Observed monthly CHIRPS precipitation compared against a 30-year same-month baseline."),
        ("DROUGHT RISK", "Experimental percentile-based classification: High / Moderate / Low."),
    ]
    for i, (label, description) in enumerate(scope):
        x = LEFT + i * (scope_w + card_gap)
        fill_rect(x, 323, scope_w, 59, PALE)
        fill_rect(x, 380, scope_w, 2.2, GREEN_2)
        text(x + 8, 365, label, 7.6, "Helvetica-Bold", GREEN)
        paragraph(x + 8, 352, description, scope_w - 17, 7.55, 9.3, max_lines=3)

    fill_rect(LEFT, 273, WIDTH, 42, PALE_LIGHT, BORDER)
    text(LEFT + 10, 299, "DATA COVERAGE & QUALITY", 7.6, "Helvetica-Bold", MUTED)
    text(LEFT + 10, 286, "Sentinel-2 NDVI", 8.2, "Helvetica-Bold", GREEN)
    fit_text(LEFT + 139, 286, acquisition_date, 130, 8.0, "Helvetica", TEXT)
    text(LEFT + 285, 286, "Rainfall baseline", 8.2, "Helvetica-Bold", GREEN)
    fit_text(LEFT + 391, 286, f"30 years: {reference}", WIDTH - 401, 7.8, "Helvetica", TEXT)

    # 05 - Processing chain (four ordered modules).
    heading("05", "Processing chain", 244)
    stages = [
        ("01", "Sentinel-2 L2A", "Selected product / NDVI"),
        ("02", "Pixel filtering", "dataMask + SCL 4/5"),
        ("03", "NDVI + rainfall", "Spectral / CHIRPS data"),
        ("04", "Percentile rule", "P10 / P20 classification"),
    ]
    stage_gap = 5
    stage_w = (WIDTH - 3 * stage_gap) / 4
    for i, (num, name, detail) in enumerate(stages):
        x = LEFT + i * (stage_w + stage_gap)
        fill_rect(x, 162, stage_w, 65, PALE_LIGHT, BORDER)
        text(x + 7, 210, num, 7.8, "Helvetica-Bold", GREEN_2)
        fit_text(x + 7, 194, name, stage_w - 15, 8.1, "Helvetica-Bold", GREEN)
        fit_text(x + 7, 180, detail, stage_w - 15, 7.0, "Helvetica", MUTED)

    # 06 - Interpretation guardrails, same two contrasting panels.
    heading("06", "Interpretation guardrails", 143)
    guard_gap = 8
    guard_w = (WIDTH - guard_gap) / 2
    fill_rect(LEFT, 66, guard_w, 64, PALE, BORDER)
    fill_rect(LEFT + guard_w + guard_gap, 66, guard_w, 64, AMBER_BG, BORDER)
    text(LEFT + 10, 115, "SUPPORTED BY THIS ANALYSIS", 7.7, "Helvetica-Bold", GREEN)
    text(LEFT + guard_w + guard_gap + 10, 115,
         "NOT ESTABLISHED BY THIS ANALYSIS", 7.7, "Helvetica-Bold", AMBER)
    supported = [
        "Vegetation condition for the selected acquisition.",
        "Monthly rainfall versus historical same-month values.",
        "Reproducible, rule-based meteorological classification.",
    ]
    limits = [
        "No operational drought warning or forecast.",
        "No causal attribution of vegetation stress.",
        "No claim of crop yield or flood prediction.",
    ]
    for i, item in enumerate(supported):
        fit_text(LEFT + 10, 101 - 12 * i, "- " + item, guard_w - 18,
                 7.0, "Helvetica", TEXT)
    for i, item in enumerate(limits):
        fit_text(LEFT + guard_w + guard_gap + 10, 101 - 12 * i, "- " + item,
                 guard_w - 18, 7.0, "Helvetica", TEXT)

    # FOOTER.
    line(LEFT, 39, RIGHT, 39)
    fit_text(LEFT, 25, f"EO Data Finder   /   {study_area}   /   {month}",
             380, 6.9, "Helvetica", MUTED)
    pdf.setFillColor(MUTED)
    pdf.setFont("Helvetica", 6.9)
    pdf.drawRightString(RIGHT, 25, "Page 2 of 3")
