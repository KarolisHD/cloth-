# Clothe Master Plan Execution Notes (Sprint 0)

This repository now contains a concrete MVP backend foundation to begin implementing the master plan:

- `backend/app/fit_engine.py`: deterministic fit engine v1 with region-level ease logic, stretch adjustments, oversized intent handling, confidence scoring.
- `backend/app/models.py`: typed API models for MeasurementSet, GarmentVariant, FitAssessment.
- `backend/app/routes/fit.py`: API contract wrapper for fit assessment.
- `backend/app/main.py`: service entry module export for local integration.
- `backend/tests/test_fit_engine.py`: initial regression coverage for restrictive detection and oversized intent behavior.
- `sql/001_core_schema.sql`: relational schema scaffold for core entities.

## Run locally

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pytest
```

## Next implementation tasks

1. Add auth and user profile endpoints.
2. Add ScanSession ingestion API and quality checks.
3. Persist fit assessments to PostgreSQL and version rules.
4. Add garment normalization worker and data-quality gate service.
