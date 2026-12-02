
import numpy as np


def calculate_drought_risk(observed_rainfall_mm, historical_rainfall_mm):
    """
    Sprint 5 - Experimental meteorological drought assessment.

    Method: Rule-Based Classification using CHIRPS percentiles.

    Historical reference: 1991-2020 (30 years).
    The historical observations must correspond to the same
    calendar month as the observed rainfall.

    Classification:
        HIGH:     Rainfall <= P10
        MODERATE: P10 < Rainfall <= P20
        LOW:      Rainfall > P20

    Sentinel-2 NDVI is a complementary vegetation indicator.
    """

    # Step 1 - Validate observed rainfall
    observed = float(observed_rainfall_mm)

    if not np.isfinite(observed) or observed < 0:
        raise ValueError("Invalid observed rainfall value.")

    # Step 2 - Validate historical CHIRPS rainfall
    historical = np.asarray(
        historical_rainfall_mm, dtype=float
    )

    if historical.ndim != 1 or historical.size != 30:
        raise ValueError(
            "Exactly 30 historical rainfall values are required."
        )

    if not np.all(np.isfinite(historical)):
        raise ValueError("Historical rainfall contains invalid values.")

    if np.any(historical < 0):
        raise ValueError("Rainfall values cannot be negative.")

    if np.all(historical == 0):
        raise ValueError("Historical rainfall baseline is all zero.")

    # Step 3 - Calculate historical percentiles
    p10 = float(np.percentile(historical, 10, method="linear"))
    p20 = float(np.percentile(historical, 20, method="linear"))

    # Step 4 - Classify meteorological drought risk
    if observed <= p10:
        level = "High"
        explanation = (
            "Monthly rainfall is at or below the historical "
            "10th percentile, indicating an unusually dry month."
        )

    elif observed <= p20:
        level = "Moderate"
        explanation = (
            "Monthly rainfall is between the historical "
            "10th and 20th percentiles."
        )

    else:
        level = "Low"
        explanation = (
            "Monthly rainfall is above the historical "
            "20th percentile."
        )

    # Step 5 - Return the assessment
    return {
        "level": level,
        "method": "CHIRPS Percentile-Based Classification",
        "referencePeriod": "1991-2020",
        "observedRainfallMm": round(observed, 2),
        "p10Mm": round(p10, 2),
        "p20Mm": round(p20, 2),
        "explanation": explanation,
        "experimental": True,
    }
