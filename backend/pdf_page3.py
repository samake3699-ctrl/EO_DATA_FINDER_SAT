"""EO Data Finder: page 3 of the approved three-page analysis report.

This module draws *only* page 3, using ReportLab vector text, tables and chart.
It does not call showPage(), save the PDF, fetch data, or modify other pages.

Function signature matches pdf_page2.draw_page2:
    draw_page3(pdf, study_area, acquisition_date,
               report_id, generated_at, analysis_data)

Required analysis_data keys (the same as on page 2):
    analysis_month, mean_ndvi, observed_rainfall_mm,
    rainfall_anomaly_pct, drought_risk
Optional dynamic keys:
    reference_period       (e.g. "1991-2020")
    reference_mean_mm      (needed for the baseline rainfall bar)
    p10_mm, p20_mm         (needed for numerical percentile explanation)
    ndvi_image_path        (path to the selected product's real NDVI PNG)
    ndvi_preview_path      (alias for ndvi_image_path)
    ndvi_image_bytes       (alternative to an image path)

The caller (FastAPI integration, to be implemented separately) is responsible
for obtaining these fields from actual analysis results. No result or satellite
image is hard-coded into this module. If a graphic/value is unavailable, the
page marks it unavailable rather than fabricating a result.
"""

from io import BytesIO
import math
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader, simpleSplit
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


def _text(pdf, x, y, value, size=8, font="Helvetica", color=TEXT):
    pdf.setFillColor(color)
    pdf.setFont(font, size)
    pdf.drawString(x, y, str(value))


def _fit(pdf, x, y, value, width, size=8, font="Helvetica-Bold", color=TEXT):
    value = str(value)
    while size > 5.2 and stringWidth(value, font, size) > width:
        size -= 0.2
    _text(pdf, x, y, value, size, font, color)


def _lines(pdf, x, y, value, width, size=8, leading=10.4,
           font="Helvetica", color=TEXT, max_lines=None):
    lines = simpleSplit(str(value), font, size, width)
    if max_lines is not None:
        while len(lines) > max_lines and size > 6.2:
            size -= 0.2
            leading = min(leading, size * 1.26)
            lines = simpleSplit(str(value), font, size, width)
    for line in lines:
        _text(pdf, x, y, line, size, font, color)
        y -= leading
    return y


def _box(pdf, x, y, width, height, fill, border=None):
    pdf.setFillColor(fill)
    if border is not None:
        pdf.setStrokeColor(border)
        pdf.setLineWidth(0.65)
    pdf.rect(x, y, width, height, fill=1, stroke=int(border is not None))


def _line(pdf, x1, y1, x2, y2, color=BORDER, width=0.7):
    pdf.setStrokeColor(color)
    pdf.setLineWidth(width)
    pdf.line(x1, y1, x2, y2)


def _section(pdf, number, name, y):
    _text(pdf, LEFT, y, f"{number}  {name}", 10.1, "Helvetica-Bold", GREEN)
    _line(pdf, LEFT, y - 6, RIGHT, y - 6)


def _header(pdf, report_id, generated_at):
    # Matches the page-2 report header, including the vector satellite.
    pdf.saveState()
    pdf.translate(52, 802)
    pdf.setStrokeColor(GREEN)
    pdf.setLineWidth(1)
    pdf.circle(0, 0, 9.5, stroke=1, fill=0)
    pdf.saveState()
    pdf.rotate(30)
    pdf.ellipse(-13, -4.5, 13, 4.5, fill=0, stroke=1)
    pdf.restoreState()
    pdf.rect(-2.2, -2.3, 4.4, 4.6, stroke=1, fill=0)
    pdf.rect(-7.3, -2.8, 3.2, 5.6, stroke=1, fill=0)
    pdf.rect(4.1, -2.8, 3.2, 5.6, stroke=1, fill=0)
    pdf.restoreState()
    _text(pdf, 66, 801, "EO Data Finder", 11.5, "Helvetica-Bold", GREEN)
    _text(pdf, 66, 790, "SATELLITE DATA SEARCH & ENVIRONMENTAL ANALYTICS", 5.7,
          color=MUTED)
    pdf.setFont("Helvetica-Bold", 11.2)
    pdf.setFillColor(GREEN)
    pdf.drawRightString(RIGHT, 801, "Environmental Analysis Report")
    _fit(pdf, 370, 790, f"Report ID: {report_id}   |   Generated: {generated_at}",
         RIGHT - 370, 6.4, "Helvetica", MUTED)
    _line(pdf, LEFT, 780, RIGHT, 780, GREEN, 1)


def _ndvi_image(pdf, analysis_data):
    x, y, width, height = LEFT, 514, 340, 210
    _box(pdf, x, y, width, height, WHITE, BORDER)
    payload = analysis_data.get("ndvi_image_bytes")
    path = analysis_data.get("ndvi_image_path") or analysis_data.get("ndvi_preview_path")
    if payload is None and not path:
        _text(pdf, x + 24, y + 112, "NDVI preview not provided", 10,
              "Helvetica-Bold", MUTED)
        _lines(pdf, x + 24, y + 93,
               "The selected product's NDVI image must be passed from the analysis pipeline.",
               width - 48, 8, 11, color=MUTED)
        return False
    try:
        if payload is not None:
            reader = ImageReader(BytesIO(payload))
        else:
            # This path comes from the application's own saved NDVI output.
            # Raise for an explicit bad path; do not silently substitute a map.
            if not Path(path).is_file():
                raise FileNotFoundError(f"NDVI preview not found: {path}")
            reader = ImageReader(str(path))
        iw, ih = reader.getSize()
        if iw <= 0 or ih <= 0:
            raise ValueError("Invalid NDVI preview dimensions")
        pad = 7
        scale = min((width - 2*pad)/iw, (height - 2*pad)/ih)
        dw, dh = iw*scale, ih*scale
        pdf.drawImage(reader, x + (width-dw)/2, y + (height-dh)/2,
                      width=dw, height=dh, mask="auto")
    except (OSError, ValueError, TypeError) as exc:
        # Fail explicitly if a supplied image cannot be embedded.
        raise ValueError("Cannot render the selected product's NDVI preview") from exc
    return True


def _nice_max(value):
    """Return a readable axis top without assuming the rainfall magnitude."""
    if value <= 0:
        return 1.0
    rough = value / 3.0
    power = 10 ** math.floor(math.log10(rough))
    step = next(m * power for m in (1, 2, 2.5, 4, 5, 10) if m * power >= rough)
    return math.ceil(value / step) * step


def _rainfall_chart(pdf, month, rainfall, reference, reference_mean, risk):
    x, y, width, height = LEFT, 322, 255, 136
    _box(pdf, x, y, width, height, WHITE, BORDER)
    _fit(pdf, x + 8, y + height - 14,
         "Observed precipitation versus historical baseline", width - 16,
         8, "Helvetica-Bold", GREEN)
    if reference_mean is None:
        _text(pdf, x + 13, y + 72, "Baseline mean not supplied", 9,
              "Helvetica-Bold", MUTED)
        _text(pdf, x + 13, y + 55,
              "Pass reference_mean_mm from CHIRPS results.", 7.5, color=MUTED)
        return
    if reference_mean < 0:
        raise ValueError("reference_mean_mm must be non-negative")
    axis_left, axis_bottom = x + 37, y + 28
    axis_height, axis_width = 67, 206
    maximum = _nice_max(max(rainfall, reference_mean))
    for i in range(4):
        val = maximum * i / 3
        yy = axis_bottom + i * axis_height / 3
        _line(pdf, axis_left, yy, axis_left + axis_width, yy, BORDER, .55)
        label = f"{val:.0f}" if val >= 3 else f"{val:g}"
        pdf.setFillColor(MUTED)
        pdf.setFont("Helvetica", 7.0)
        pdf.drawRightString(axis_left-6, yy-2, label)
    bars = [
        (axis_left + 44, rainfall, AMBER if risk == "HIGH" else GREEN_2,
         month.split(" ")[0][:3] + " " + month.split(" ")[-1]),
        (axis_left + 145, reference_mean, HexColor("#75AA93"), reference),
    ]
    for cx, value, fill, label in bars:
        bw = 53
        bh = max(0, value / maximum * axis_height)
        if bh > 0:
            _box(pdf, cx-bw/2, axis_bottom, bw, bh, fill)
        pdf.setFont("Helvetica-Bold", 7.3)
        pdf.setFillColor(TEXT)
        pdf.drawCentredString(cx, min(y + 112, axis_bottom + bh + 7), f"{value:.2f} mm")
        pdf.setFont("Helvetica", 7.2)
        pdf.setFillColor(MUTED)
        pdf.drawCentredString(cx, y+12, str(label))


def draw_page3(pdf, study_area, acquisition_date, report_id, generated_at,
               analysis_data):
    """Draw page 3 exactly once, with values/image provided by analysis_data."""
    month = str(analysis_data["analysis_month"])
    ndvi = float(analysis_data["mean_ndvi"])
    rainfall = float(analysis_data["observed_rainfall_mm"])
    anomaly = float(analysis_data["rainfall_anomaly_pct"])
    risk = str(analysis_data["drought_risk"]).strip().upper()
    reference = str(analysis_data.get("reference_period", "1991-2020"))
    reference_mean = analysis_data.get("reference_mean_mm")
    if reference_mean is not None:
        reference_mean = float(reference_mean)
    p10 = analysis_data.get("p10_mm")
    p20 = analysis_data.get("p20_mm")
    p10 = None if p10 is None else float(p10)
    p20 = None if p20 is None else float(p20)
    if p10 is not None and p20 is not None and p10 > p20:
        raise ValueError("Expected p10_mm <= p20_mm")
    if rainfall < 0:
        raise ValueError("observed_rainfall_mm must be non-negative")
    if not all(math.isfinite(v) for v in
               [ndvi, rainfall, anomaly] +
               ([reference_mean] if reference_mean is not None else []) +
               ([p10] if p10 is not None else []) +
               ([p20] if p20 is not None else [])):
        raise ValueError("Analysis values must be finite")

    _header(pdf, report_id, generated_at)

    # 07 Scientific evidence - the map is an actual selected-product image,
    # not a screenshot of a pre-made PDF or a fabricated map.
    _section(pdf, "07", "Scientific evidence - vegetation analysis", 751)
    image_available = _ndvi_image(pdf, analysis_data)
    stats_x, stats_w = 389, RIGHT - 389
    stats = [
        ("ACQUISITION", acquisition_date),
        ("MEAN NDVI", f"{ndvi:.4f}"),
        ("NDVI FORMULA", "(B08-B04)/(B08+B04)"),
        ("RASTER FILTER", "SCL 4/5 + dataMask"),
    ]
    for i, (label, value) in enumerate(stats):
        yy = 670 - i*50
        _box(pdf, stats_x, yy, stats_w, 45, PALE_LIGHT)
        _text(pdf, stats_x + 10, yy + 31, label, 7.5,
              "Helvetica-Bold", MUTED)
        _fit(pdf, stats_x + 10, yy + 12, value, stats_w - 18,
             11.5 if i < 2 else 8.7, "Helvetica-Bold", GREEN)
    cap = (
        f"Figure 1. Product-specific Sentinel-2 NDVI preview for {acquisition_date}. "
        "Brighter green pixels indicate a higher vegetation-index signal; "
        "colors are not drought-risk classes."
        if image_available else
        "Figure 1. The selected-product NDVI preview is unavailable in this report input."
    )
    _lines(pdf, LEFT, 504, cap, WIDTH, 7.45, 10.0, color=MUTED, max_lines=2)

    # 08 Monthly CHIRPS rainfall and historical mean.
    _section(pdf, "08", "Rainfall analysis", 477)
    _rainfall_chart(pdf, month, rainfall, reference, reference_mean, risk)
    table_x, table_y, table_w, table_h = 310, 322, RIGHT - 310, 136
    _box(pdf, table_x, table_y, table_w, table_h, PALE_LIGHT, BORDER)
    _box(pdf, table_x, table_y + 116, table_w, 20, GREEN)
    _text(pdf, table_x + 10, table_y + 123, "RAINFALL METRIC", 8,
          "Helvetica-Bold", WHITE)
    pdf.setFillColor(WHITE)
    pdf.setFont("Helvetica-Bold", 8)
    pdf.drawRightString(RIGHT - 10, table_y + 123, "VALUE")
    rows = [
        ("Observed month", month),
        ("Baseline period", reference),
        ("Observed rainfall", f"{rainfall:.2f} mm"),
        ("Baseline mean", f"{reference_mean:.2f} mm" if reference_mean is not None else "Not supplied"),
        ("Anomaly", f"{anomaly:+.2f}%"),
    ]
    for i, (label, value) in enumerate(rows):
        yy = table_y + 96 - 22*i
        _line(pdf, table_x, yy-4, RIGHT, yy-4)
        _text(pdf, table_x+10, yy + 1, label, 7.9)
        pdf.setFont("Helvetica-Bold", 8.0)
        pdf.setFillColor(GREEN)
        pdf.drawRightString(RIGHT-10, yy + 1, str(value))
    _lines(pdf, LEFT, 309,
           f"Figure 2. Observed {month} CHIRPS rainfall at the pilot point and "
           f"the historical mean ({reference}).",
           WIDTH, 7.35, 9.5, color=MUTED, max_lines=2)

    # 09 Experimental percentile risk classification.
    _section(pdf, "09", "Experimental drought-risk assessment", 288)
    risk_bg = AMBER_BG if risk in {"HIGH", "MODERATE"} else PALE
    risk_ink = RED if risk == "HIGH" else (AMBER if risk == "MODERATE" else GREEN_2)
    _box(pdf, LEFT, 218, WIDTH, 58, risk_bg, BORDER)
    _box(pdf, LEFT, 218, 4, 58, AMBER if risk in {"HIGH", "MODERATE"} else GREEN_2)
    _text(pdf, LEFT+13, 260, "RISK LEVEL", 7.7, "Helvetica-Bold", MUTED)
    _fit(pdf, LEFT+13, 234, risk, 102, 17.4, "Helvetica-Bold", risk_ink)
    if p10 is not None and p20 is not None:
        if rainfall <= p10:
            comparison = "Rainfall is at or below P10."
        elif rainfall <= p20:
            comparison = "Rainfall is above P10 and at or below P20."
        else:
            comparison = "Rainfall is above P20."
        explanation = (f"Rule: {month} rainfall ({rainfall:.2f} mm) compared with "
                       f"historical P10 = {p10:.2f} mm and P20 = {p20:.2f} mm. "
                       f"{comparison}")
    else:
        explanation = ("The experimental risk category is supplied by the analysis. "
                       "Numerical P10/P20 thresholds are not included in this report input.")
    _lines(pdf, 169, 256, explanation, RIGHT-181,
           8.1, 10.4, max_lines=3)

    # 10 Transparent data sources and calculation methods.
    _section(pdf, "10", "Data sources and reproducibility", 192)
    gap = 7
    pw = (WIDTH-gap)/2
    for i in range(2):
        _box(pdf, LEFT+i*(pw+gap), 133, pw, 47, PALE_LIGHT, BORDER)
    _text(pdf, LEFT+9, 165, "PRIMARY SOURCES", 7.7, "Helvetica-Bold", GREEN)
    _text(pdf, LEFT+9, 152, "Sentinel-2 Level-2A - Copernicus Data Space", 7.5)
    _text(pdf, LEFT+9, 140, "CHIRPS v3 monthly rainfall - UCSB CHC", 7.5)
    x2 = LEFT+pw+gap+9
    _text(pdf, x2, 165, "PROCESSING METHOD", 7.7, "Helvetica-Bold", GREEN)
    _fit(pdf, x2, 152, f"NDVI: B04/B08 + mask; CHIRPS: {reference}",
         pw-18, 7.5, "Helvetica", TEXT)
    _text(pdf, x2, 140, "P10/P20: linear percentile method (NumPy)",
          7.5)

    # 11 Restrained conclusion; avoids forecasting or attribution claims.
    _section(pdf, "11", "Conclusion", 115)
    conclusion = (
        f"{month} rainfall at the Sikasso pilot point was {anomaly:+.2f}% "
        f"relative to the {reference} same-month mean and is classified as "
        f"{risk} by the project-specific P10/P20 rule. "
        f"Mean NDVI {ndvi:.4f} describes the selected scene independently. "
        "This experimental screening is not an operational drought warning."
    )
    _lines(pdf, LEFT+3, 95, conclusion, WIDTH-6, 8.1, 10.7,
           max_lines=3)

    # Footer.
    _line(pdf, LEFT, 39, RIGHT, 39)
    _fit(pdf, LEFT, 25,
         f"EO Data Finder   /   {study_area}   /   {month}",
         390, 6.9, "Helvetica", MUTED)
    pdf.setFillColor(MUTED)
    pdf.setFont("Helvetica", 6.9)
    pdf.drawRightString(RIGHT, 25, "Page 3 of 3")
