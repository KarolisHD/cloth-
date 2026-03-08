from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class MeasurementSource(str, Enum):
    measured = "measured_value"
    estimated = "estimated_value"
    user_corrected = "user_corrected_value"
    inferred = "inferred_value"


@dataclass
class MeasurementValue:
    value_cm: float
    ci_low_cm: float
    ci_high_cm: float
    confidence: float
    source: MeasurementSource


@dataclass
class MeasurementSet:
    user_id: str
    measurements: Dict[str, MeasurementValue]


class GarmentCategory(str, Enum):
    top = "top"
    jacket = "jacket"
    pants = "pants"


class GarmentCut(str, Enum):
    slim = "slim"
    regular = "regular"
    relaxed = "relaxed"
    oversized = "oversized"


class StretchClass(str, Enum):
    none = "none"
    low = "low"
    medium = "medium"
    high = "high"


@dataclass
class GarmentVariant:
    id: str
    category: GarmentCategory
    cut: GarmentCut
    stretch: StretchClass
    dimensions_cm: Dict[str, float]
    data_quality_score: float


@dataclass
class RegionAssessment:
    region: str
    delta_cm: float
    status: str
    severity: str
    confidence: float
    explanation: str
    suggestion: str


@dataclass
class FitAssessment:
    overall_score: float
    confidence_score: float
    region_results: List[RegionAssessment] = field(default_factory=list)
    intent_adjustments: List[str] = field(default_factory=list)
    uncertainty_reasons: List[str] = field(default_factory=list)
