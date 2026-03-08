"""API route contract placeholder.

A FastAPI adapter can wrap `assess_fit` from `fit_engine.py` when web deps are installed.
"""

from dataclasses import dataclass

from fit_engine import assess_fit
from models import FitAssessment, GarmentVariant, MeasurementSet


@dataclass
class FitRequest:
    measurements: MeasurementSet
    garment: GarmentVariant


def fit_assess(payload: FitRequest) -> FitAssessment:
    return assess_fit(payload.measurements, payload.garment)
