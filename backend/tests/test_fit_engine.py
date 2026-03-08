from fit_engine import assess_fit
from models import GarmentCategory, GarmentCut, GarmentVariant, MeasurementSet, MeasurementSource, MeasurementValue, StretchClass


def _measure(v: float):
    return MeasurementValue(
        value_cm=v,
        ci_low_cm=max(0.1, v - 1.0),
        ci_high_cm=v + 1.0,
        confidence=0.9,
        source=MeasurementSource.estimated,
    )


def test_restrictive_sleeve_detected():
    ms = MeasurementSet(
        user_id="u1",
        measurements={
            "chest": _measure(100),
            "waist": _measure(86),
            "sleeve_length": _measure(63),
            "torso_length": _measure(62),
            "shoulder_width": _measure(46),
        },
    )
    g = GarmentVariant(
        id="g1",
        category=GarmentCategory.jacket,
        cut=GarmentCut.regular,
        stretch=StretchClass.none,
        dimensions_cm={"chest": 104, "waist": 89, "sleeve_length": 60.5, "torso_length": 63, "shoulder_width": 45.5},
        data_quality_score=0.85,
    )
    result = assess_fit(ms, g)
    sleeve = next(r for r in result.region_results if r.region == "sleeve_length")
    assert sleeve.status == "restrictive"
    assert result.confidence_score > 70


def test_oversized_not_flagged_as_problem_for_chest_waist():
    ms = MeasurementSet(
        user_id="u1",
        measurements={
            "chest": _measure(98),
            "waist": _measure(82),
            "sleeve_length": _measure(62),
            "torso_length": _measure(61),
            "shoulder_width": _measure(45),
        },
    )
    g = GarmentVariant(
        id="g2",
        category=GarmentCategory.top,
        cut=GarmentCut.oversized,
        stretch=StretchClass.low,
        dimensions_cm={"chest": 116, "waist": 106, "sleeve_length": 63, "torso_length": 63, "shoulder_width": 47},
        data_quality_score=0.9,
    )
    result = assess_fit(ms, g)
    chest = next(r for r in result.region_results if r.region == "chest")
    waist = next(r for r in result.region_results if r.region == "waist")
    assert chest.status == "intentional_oversized"
    assert waist.status == "intentional_oversized"
