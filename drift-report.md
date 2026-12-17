# Evidently Data Drift Report (ml-app)

## Overview
- Reference dataset: baseline request distribution (`reference_requests.csv`)
- Current dataset: deliberately shifted request batch (`shifted_requests.csv`)
- Evaluation tool: Evidently 0.7.23 (`Report` from `evidently.core.report`, `DataDriftPreset` from `evidently.presets`)
- Regenerate all artifacts with: `python generate_drift_report.py`

## Generated artifacts
- `reference_requests.csv` — 500 baseline rows generated deterministically (seed 42)
- `shifted_requests.csv` — 500 deliberately shifted rows
- `evidently-drift-report.html` — full Evidently HTML report produced by `DataDriftPreset`

## Observed result (from the generated report)
- Dataset drift: **detected** (share of drifted columns = 1.0, drift detection threshold = 0.5).
- Drifted columns: 4 of 4 — `feature_1`, `feature_2`, `feature_3`, `prediction`.
- Statistical tests used: K-S p-value for numeric features; Z-test p-value for the categorical `prediction` field.
- Prediction distribution shifted from roughly 65% class `0` / 35% class `1` in reference to roughly 31% class `0` / 69% class `1` in the shifted batch.

## Shifted Inputs and Observed Impact
- Feature / input shift: input values and request payload ranges shifted upward or out of baseline bounds compared to reference traffic.
- Prediction shift: model prediction distribution changed alongside the shifted input batch.
- Actionable follow-up: inspect feature distributions, re-check preprocessing or model assumptions, and retrain or recalibrate when drift persists.
