from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from models import FitAssessment, GarmentCategory, GarmentCut, GarmentVariant, MeasurementSet, RegionAssessment


@dataclass(frozen=True)
class EaseRange:
    restrictive_max: float
    ideal_min: float
    ideal_max: float
    relaxed_max: float


EASE_PROFILES: Dict[GarmentCategory, Dict[str, EaseRange]] = {
    GarmentCategory.top: {
        "chest": EaseRange(-0.5, 2.0, 6.0, 10.0),
        "waist": EaseRange(-0.5, 1.0, 5.0, 9.0),
        "sleeve_length": EaseRange(-2.0, -0.5, 1.5, 3.5),
        "torso_length": EaseRange(-1.5, -0.5, 2.0, 4.0),
        "shoulder_width": EaseRange(-0.5, 0.3, 1.8, 3.0),
    },
    GarmentCategory.jacket: {
        "chest": EaseRange(0.5, 3.0, 7.0, 11.0),
        "waist": EaseRange(0.2, 2.0, 6.0, 10.0),
        "sleeve_length": EaseRange(-1.5, -0.5, 1.2, 3.0),
        "torso_length": EaseRange(-1.0, -0.2, 2.0, 4.0),
        "shoulder_width": EaseRange(-0.2, 0.4, 1.5, 2.8),
    },
    GarmentCategory.pants: {
        "waist": EaseRange(-0.5, 0.5, 3.0, 5.5),
        "hip": EaseRange(0.0, 1.5, 4.5, 7.0),
        "thigh": EaseRange(0.0, 1.0, 4.0, 6.5),
        "inseam": EaseRange(-2.0, -0.5, 1.0, 2.5),
        "rise": EaseRange(-1.0, -0.3, 1.0, 2.0),
    },
}

STRETCH_BONUS = {
    "none": 0.0,
    "low": 0.6,
    "medium": 1.2,
    "high": 2.0,
}


def _status(delta: float, r: EaseRange) -> str:
    if delta <= r.restrictive_max:
        return "restrictive"
    if r.ideal_min <= delta <= r.ideal_max:
        return "ideal"
    if delta <= r.relaxed_max:
        return "relaxed"
    return "excessive"


def _severity(status: str, delta: float) -> str:
    if status == "ideal":
        return "low"
    if status == "relaxed":
        return "low" if abs(delta) < 6 else "medium"
    if status == "excessive":
        return "medium" if abs(delta) < 9 else "high"
    return "medium" if abs(delta) < 2 else "high"


def assess_fit(measurements: MeasurementSet, garment: GarmentVariant) -> FitAssessment:
    profile = EASE_PROFILES[garment.category]
    stretch = STRETCH_BONUS[garment.stretch.value]
    regions: List[RegionAssessment] = []
    uncertainty_reasons: List[str] = []
    intent_adjustments: List[str] = []

    if garment.cut == GarmentCut.oversized:
        intent_adjustments.append("Oversized cut: relaxed chest/waist is intentional unless anchor regions fail.")

    for region, r in profile.items():
        if region not in measurements.measurements or region not in garment.dimensions_cm:
            uncertainty_reasons.append(f"Missing {region} data.")
            continue
        body = measurements.measurements[region]
        delta = garment.dimensions_cm[region] - body.value_cm + stretch
        status = _status(delta, r)
        if garment.cut == GarmentCut.oversized and region in {"chest", "waist"} and status in {"relaxed", "excessive"}:
            status = "intentional_oversized"
        explanation = f"{region.replace('_', ' ').title()} ease is {delta:.1f} cm."
        suggestion = "No change needed."
        if status == "restrictive":
            suggestion = "Try one size up or a relaxed cut."
        elif status == "excessive":
            suggestion = "Try one size down or a slimmer cut."

        region_conf = min(body.confidence, garment.data_quality_score)
        regions.append(
            RegionAssessment(
                region=region,
                delta_cm=round(delta, 2),
                status=status,
                severity=_severity(status, delta),
                confidence=round(region_conf, 2),
                explanation=explanation,
                suggestion=suggestion,
            )
        )

    if not regions:
        return FitAssessment(
            overall_score=0,
            confidence_score=0,
            region_results=[],
            intent_adjustments=intent_adjustments,
            uncertainty_reasons=list(set(uncertainty_reasons + ["Insufficient data for fit assessment."])),
        )

    restrictive = sum(1 for r in regions if r.status == "restrictive")
    excessive = sum(1 for r in regions if r.status == "excessive")
    penalties = restrictive * 22 + excessive * 12
    overall = max(0.0, 100.0 - penalties)
    conf = (sum(r.confidence for r in regions) / len(regions)) * 100

    return FitAssessment(
        overall_score=round(overall, 1),
        confidence_score=round(conf, 1),
        region_results=regions,
        intent_adjustments=intent_adjustments,
        uncertainty_reasons=sorted(set(uncertainty_reasons)),
    )
