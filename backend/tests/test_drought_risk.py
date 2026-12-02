
import pytest

from drought_risk import calculate_drought_risk


# 30 synthetic historical rainfall values
HISTORICAL_RAINFALL = list(range(10, 310, 10))


@pytest.mark.parametrize(
    "observed, expected_level",
    [
        (20, "High"),
        (60, "Moderate"),
        (150, "Low"),
    ],
)
def test_drought_risk_levels(observed, expected_level):
    result = calculate_drought_risk(
        observed,
        HISTORICAL_RAINFALL
    )

    assert result["level"] == expected_level


def test_percentile_calculation():
    result = calculate_drought_risk(
        60,
        HISTORICAL_RAINFALL
    )

    assert result["p10Mm"] == pytest.approx(39.0)
    assert result["p20Mm"] == pytest.approx(68.0)


def test_percentile_boundaries():
    # Rainfall exactly at P10 must be High
    result_p10 = calculate_drought_risk(
        39, HISTORICAL_RAINFALL
    )
    assert result_p10["level"] == "High"

    # Rainfall exactly at P20 must be Moderate
    result_p20 = calculate_drought_risk(
        68, HISTORICAL_RAINFALL
    )
    assert result_p20["level"] == "Moderate"


def test_invalid_historical_data():
    with pytest.raises(ValueError):
        calculate_drought_risk(50, [10, 20, 30])


def test_negative_rainfall():
    with pytest.raises(ValueError):
        calculate_drought_risk(
            -10, HISTORICAL_RAINFALL
        )


def test_missing_rainfall_value():
    with pytest.raises(ValueError):
        calculate_drought_risk(
            float("nan"), HISTORICAL_RAINFALL
        )
