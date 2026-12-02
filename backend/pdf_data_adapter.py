"""Map real CHIRPS results to the approved EO Data Finder PDF schema.

This module does not run scientific calculations, infer NDVI results,
or modify the PDF layout. NDVI statistics and imagery are added later
from the selected Sentinel-2 product's analysis.
"""

from calendar import month_name


def adapt_chirps_for_pdf(chirps_result: dict) -> dict:
    """Return the rainfall-only fields expected by pdf_page2/pdf_page3.

    Parameters
    ----------
    chirps_result : dict
        Result of analysis_results.get_chirps_results(year, month).

    Returns
    -------
    dict
        CHIRPS-derived PDF fields. No mean_ndvi or NDVI preview is invented.
    """
    year_str, month_str = chirps_result["analysisMonth"].split("-")
    year, month = int(year_str), int(month_str)
    if not 1 <= month <= 12:
        raise ValueError(f"Invalid CHIRPS analysis month: {month}")

    reference = chirps_result["primaryReference"]
    risk = chirps_result["droughtRisk"]

    return {
        "analysis_month": f"{month_name[month]} {year}",
        "observed_rainfall_mm": chirps_result["observedRainfallMm"],
        "rainfall_anomaly_pct": reference["anomalyPercent"],
        "reference_period": reference["period"],
        "reference_mean_mm": reference["averageMm"],
        "drought_risk": risk["level"],
        "p10_mm": risk["p10Mm"],
        "p20_mm": risk["p20Mm"],
        "rainfall_source": f"{chirps_result['source']} / pilot point",
    }


def adapt_selected_product_for_pdf(api_result: dict, data_dir=None) -> dict:
    """Prepare the approved PDF's inputs from a selected-product API result.

    ``api_result`` is the response of
    GET /api/analysis/products/{product_id}. The NDVI preview must already
    exist (after the product's ``prepare`` endpoint has run).

    Returns a dictionary with product_id, study_area, acquisition_date,
    and analysis_data, which can be passed to ``generate_report_pdf``.
    No rainfall/NDVI values are invented or recomputed here.
    """
    from datetime import date
    from pathlib import Path
    from uuid import UUID
    from math import isfinite

    ndvi_result = api_result["ndviAnalysis"]
    rainfall_result = api_result["rainfallAnalysis"]

    # A UUID prevents a file path being built from an arbitrary identifier.
    product_id = str(UUID(ndvi_result["productId"]))
    acquisition = date.fromisoformat(ndvi_result["acquisitionDate"][:10])
    analysis_month = f"{acquisition.year:04d}-{acquisition.month:02d}"

    if rainfall_result["analysisMonth"] != analysis_month:
        raise ValueError(
            "CHIRPS month does not match the selected Sentinel-2 acquisition."
        )

    mean_ndvi = float(ndvi_result["ndvi"]["mean"])
    if not isfinite(mean_ndvi) or not -1 <= mean_ndvi <= 1:
        raise ValueError("Invalid mean NDVI for the selected product.")

    if data_dir is None:
        data_dir = Path(__file__).resolve().parent / "data" / "sentinel2"
    preview_path = Path(data_dir) / f"{product_id}_ndvi_preview.png"

    if not preview_path.is_file():
        raise FileNotFoundError(
            f"NDVI preview missing for selected product: {preview_path}"
        )

    analysis_data = adapt_chirps_for_pdf(rainfall_result)
    analysis_data.update({
        "mean_ndvi": mean_ndvi,
        "ndvi_image_path": str(preview_path.resolve()),
        "product_type": ndvi_result["source"],
        "product_display_name": ndvi_result["productName"],
    })

    return {
        "product_id": product_id,
        "study_area": rainfall_result["pilotArea"],
        "acquisition_date": (
            f"{acquisition.day:02d} {month_name[acquisition.month]} "
            f"{acquisition.year}"
        ),
        "analysis_data": analysis_data,
    }
