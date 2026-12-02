"""Sprint 5 regression tests for the dynamic PDF export endpoint.

These tests use synthetic API fixtures and a temporary NDVI PNG. They do NOT
fetch satellite imagery, download CHIRPS data, or depend on local product files.
They check API/PDF integration and dynamic field mapping; scientific calculation
tests remain in the existing test suite.
"""

import re

import pytest
from fastapi.testclient import TestClient
from PIL import Image

import main
import pdf_data_adapter
import pdf_report


@pytest.mark.parametrize(
    "acquisition_date,analysis_month,mean_ndvi,rainfall,anomaly,risk",
    [
        ("2025-10-10", "2025-10", 0.3463, 38.25, -60.19, "High"),
        ("2026-10-23", "2026-10", 0.3357, 116.06, 20.80, "Low"),
    ],
)
def test_export_pdf_is_dynamic_and_three_pages(
    tmp_path,
    monkeypatch,
    acquisition_date,
    analysis_month,
    mean_ndvi,
    rainfall,
    anomaly,
    risk,
):
    """The selected product drives a valid three-page PDF download."""
    product_id = "12345678-1234-4234-8234-123456789abc"
    source_result = {
        "ndviAnalysis": {
            "productId": product_id,
            "productName": "S2_TEST_PRODUCT.SAFE",
            "acquisitionDate": acquisition_date,
            "source": "Sentinel-2 Level-2A",
            "ndvi": {"mean": mean_ndvi},
        },
        "rainfallAnalysis": {
            "pilotArea": "Sikasso, Mali",
            "source": "CHIRPS v3",
            "analysisMonth": analysis_month,
            "observedRainfallMm": rainfall,
            "primaryReference": {
                "period": "1991-2020",
                "averageMm": 96.08,
                "anomalyPercent": anomaly,
            },
            "droughtRisk": {
                "level": risk,
                "p10Mm": 43.80,
                "p20Mm": 62.93,
            },
        },
    }

    # The PDF needs a real image file, but no real satellite download is used.
    Image.new("RGB", (40, 40), (104, 158, 113)).save(
        tmp_path / f"{product_id}_ndvi_preview.png"
    )

    monkeypatch.setattr(
        main, "get_selected_product_analysis", lambda pid: source_result
    )

    original_adapter = pdf_data_adapter.adapt_selected_product_for_pdf
    monkeypatch.setattr(
        pdf_data_adapter,
        "adapt_selected_product_for_pdf",
        lambda data: original_adapter(data, data_dir=tmp_path),
    )

    original_generator = pdf_report.generate_report_pdf
    captured = {}

    def generate_and_record(*args):
        captured["args"] = args
        return original_generator(*args)

    monkeypatch.setattr(pdf_report, "generate_report_pdf", generate_and_record)

    response = TestClient(main.app).get(
        f"/api/analysis/products/{product_id}/export-pdf"
    )

    assert response.status_code == 200, response.text
    assert response.headers["content-type"].startswith("application/pdf")
    assert "attachment;" in response.headers["content-disposition"]
    assert response.headers["cache-control"] == "no-store"
    assert response.content.startswith(b"%PDF-")
    assert len(re.findall(rb"/Type\s*/Page\b", response.content)) == 3

    assert captured["args"][0] == product_id
    assert captured["args"][2].endswith(acquisition_date[:4])
    analysis = captured["args"][5]
    assert analysis["mean_ndvi"] == pytest.approx(mean_ndvi)
    assert analysis["observed_rainfall_mm"] == pytest.approx(rainfall)
    assert analysis["rainfall_anomaly_pct"] == pytest.approx(anomaly)
    assert analysis["drought_risk"] == risk
    assert analysis["analysis_month"] == (
        "October " + acquisition_date[:4]
    )
    assert analysis["p10_mm"] == pytest.approx(43.8)
    assert analysis["p20_mm"] == pytest.approx(62.93)
    assert analysis["ndvi_image_path"].endswith("_ndvi_preview.png")


def test_export_pdf_missing_selected_product(monkeypatch):
    """A missing prepared product must not trigger an empty or wrong PDF."""
    from fastapi import HTTPException

    def missing_product(_product_id):
        raise HTTPException(status_code=404, detail="NDVI analysis not found")

    monkeypatch.setattr(main, "get_selected_product_analysis", missing_product)

    response = TestClient(main.app).get(
        "/api/analysis/products/12345678-1234-4234-8234-123456789abc/export-pdf"
    )
    assert response.status_code == 404
    assert not response.content.startswith(b"%PDF-")
