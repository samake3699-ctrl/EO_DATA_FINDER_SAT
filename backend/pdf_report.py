from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
from pdf_page2 import draw_page2
from pdf_page3 import draw_page3
from pdf_cover import draw_cover

# A4 page dimensions (in points)
PAGE_WIDTH, PAGE_HEIGHT = A4
def draw_cover_header(pdf):
    green = HexColor("#124C3D")
    white = HexColor("#FFFFFF")

    # Green banner
    pdf.setFillColor(green)
    pdf.rect(
        42, PAGE_HEIGHT - 119,
        PAGE_WIDTH - 84, 76,
        fill=1, stroke=0
    )

    # Satellite logo (vector drawing)
    pdf.saveState()
    pdf.translate(73, PAGE_HEIGHT - 82)

    pdf.setStrokeColor(white)
    pdf.setLineWidth(1.2)
    pdf.circle(0, 0, 18, fill=0, stroke=1)

    pdf.saveState()
    pdf.rotate(31)
    pdf.ellipse(-20, -8, 20, 8, fill=0, stroke=1)
    pdf.restoreState()

    pdf.saveState()
    pdf.rotate(-24)
    pdf.roundRect(-3, -4, 6, 8, 1, fill=0, stroke=1)
    pdf.rect(-12, -5.5, 7, 11, fill=0, stroke=1)
    pdf.rect(5, -5.5, 7, 11, fill=0, stroke=1)
    pdf.restoreState()

    pdf.restoreState()

    # Project name
    pdf.setFillColor(white)
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(
        104, PAGE_HEIGHT - 78,
        "EO Data Finder"
    )

    pdf.setFont("Helvetica", 7)
    pdf.drawString(
        104, PAGE_HEIGHT - 96,
        "SATELLITE DATA SEARCH & ENVIRONMENTAL ANALYTICS"
    )

def draw_cover_title(pdf):
    green = HexColor("#124C3D")
    gray = HexColor("#64756F")

    # Section label
    pdf.setFillColor(green)
    pdf.setFont("Helvetica-Bold", 9)
    pdf.drawString(
        65, PAGE_HEIGHT - 195,
        "SENTINEL-2  /  ENVIRONMENTAL INTELLIGENCE"
    )

    # Main title
    pdf.setFont("Helvetica-Bold", 32)
    pdf.drawString(
        65, PAGE_HEIGHT - 240,
        "Environmental"
    )
    pdf.drawString(
        65, PAGE_HEIGHT - 278,
        "Analysis Report"
    )

    # Subtitle
    pdf.setFillColor(gray)
    pdf.setFont("Helvetica", 10)
    pdf.drawString(
        65, PAGE_HEIGHT - 306,
        "Vegetation condition, rainfall anomaly, and experimental"
    )
    pdf.drawString(
        65, PAGE_HEIGHT - 321,
        "drought-risk assessment for a selected Earth observation product."
    )
def draw_cover_product(pdf, product_id):
    green = HexColor("#124C3D")
    light_green = HexColor("#EDF6F1")

    # Selected product panel
    x = 65
    y = PAGE_HEIGHT - 440
    width = PAGE_WIDTH - 130
    height = 65

    pdf.setFillColor(light_green)
    pdf.rect(x, y, width, height, fill=1, stroke=0)

    pdf.setFillColor(green)
    pdf.rect(x, y, 4, height, fill=1, stroke=0)

    pdf.setFont("Helvetica-Bold", 8)
    pdf.drawString(x + 16, y + 43, "SELECTED PRODUCT")

    pdf.setFont("Courier-Bold", 8)
    pdf.drawString(x + 16, y + 24, product_id)

    pdf.setFont("Helvetica", 8)
    pdf.drawString(
        x + 16,
        y + 11,
        "Sentinel-2 Level-2A surface reflectance product"
    )

def draw_cover_metadata(pdf, study_area, acquisition_date):
    green = HexColor("#124C3D")
    gray = HexColor("#64756F")
    line_color = HexColor("#DCE5E1")

    y = PAGE_HEIGHT - 480

    # Column 1: Study area
    pdf.setStrokeColor(line_color)
    pdf.line(65, y, 290, y)

    pdf.setFillColor(gray)
    pdf.setFont("Helvetica-Bold", 8)
    pdf.drawString(65, y - 16, "STUDY AREA")

    pdf.setFillColor(green)
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(65, y - 35, study_area)

    # Column 2: Acquisition date
    pdf.setStrokeColor(line_color)
    pdf.line(315, y, PAGE_WIDTH - 65, y)

    pdf.setFillColor(gray)
    pdf.setFont("Helvetica-Bold", 8)
    pdf.drawString(315, y - 16, "ACQUISITION DATE")

    pdf.setFillColor(green)
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(315, y - 35, acquisition_date)

def draw_cover_traceability(pdf, report_id, generated_at):
    green = HexColor("#124C3D")
    gray = HexColor("#64756F")
    line_color = HexColor("#DCE5E1")

    y = PAGE_HEIGHT - 545

    # Column 1: Report ID
    pdf.setStrokeColor(line_color)
    pdf.line(65, y, 290, y)

    pdf.setFillColor(gray)
    pdf.setFont("Helvetica-Bold", 8)
    pdf.drawString(65, y - 16, "REPORT ID")

    pdf.setFillColor(green)
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(65, y - 35, report_id)

    # Column 2: Generation date
    pdf.setStrokeColor(line_color)
    pdf.line(315, y, PAGE_WIDTH - 65, y)

    pdf.setFillColor(gray)
    pdf.setFont("Helvetica-Bold", 8)
    pdf.drawString(315, y - 16, "GENERATED")

    pdf.setFillColor(green)
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(315, y - 35, generated_at)

def draw_cover_academic_info(pdf):
    green = HexColor("#124C3D")
    gray = HexColor("#64756F")
    line_color = HexColor("#DCE5E1")

    # Academic information heading
    pdf.setFillColor(green)
    pdf.setFont("Helvetica-Bold", 9)
    pdf.drawString(65, 218, "ACADEMIC INFORMATION")

    pdf.setStrokeColor(line_color)
    pdf.line(65, 205, PAGE_WIDTH - 65, 205)

    # First row
    pdf.setFillColor(gray)
    pdf.setFont("Helvetica-Bold", 8)
    pdf.drawString(65, 183, "AUTHOR")
    pdf.drawString(315, 183, "GROUP")

    pdf.setFillColor(green)
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(65, 164, "Adama SAMAKE")
    pdf.drawString(315, 164, "M80-103CB-26")

    # Second row
    pdf.setFillColor(gray)
    pdf.setFont("Helvetica-Bold", 8)
    pdf.drawString(65, 136, "UNIVERSITY")
    pdf.drawString(315, 136, "COURSE")

    pdf.setFillColor(green)
    pdf.setFont("Helvetica", 9)
    pdf.drawString(65, 118, "Moscow Aviation Institute (MAI)")
    pdf.drawString(315, 118, "Agile Methodologies")

    # Document type
    pdf.setFillColor(gray)
    pdf.setFont("Helvetica-Bold", 8)
    pdf.drawString(65, 90, "DOCUMENT TYPE")

    pdf.setFillColor(green)
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(65, 72, "University Project Report")

def generate_report_pdf(
    product_id,
    study_area,
    acquisition_date,
    report_id,
    generated_at,
    analysis_data
):
    buffer = BytesIO()

    pdf = canvas.Canvas(
        buffer,
        pagesize=A4
    )

    pdf.setTitle("EO Data Finder - Environmental Analysis Report")
    pdf.setAuthor("Adama SAMAKE")
    pdf.setSubject("Environmental monitoring - University project")

    # ==================================
    # PAGE 1 - COVER
    # ==================================
    draw_cover(
        pdf,
        product_id,
        study_area,
        acquisition_date,
        report_id,
        generated_at,
        analysis_data
    )

    pdf.showPage()

    # ==================================
    # PAGE 2 - EXECUTIVE SUMMARY
    # ==================================
    draw_page2(
        pdf,
        study_area,
        acquisition_date,
        report_id,
        generated_at,
        analysis_data
    )

    pdf.showPage()

    # ==================================
    # PAGE 3 - SCIENTIFIC EVIDENCE
    # ==================================
    draw_page3(
        pdf,
        study_area,
        acquisition_date,
        report_id,
        generated_at,
        analysis_data
    )

    # Finalize the PDF
    pdf.save()

    return buffer.getvalue()