# Evidently Data Drift Report (ml-app)

## Overview
- Reference dataset: baseline request distribution (`reference_requests.csv`)
- Current dataset: deliberately shifted request batch (`shifted_requests.csv`)
- Evaluation tool: Evidently (`DataDriftPreset` / drift summary)

## Shifted Inputs and Observed Impact
- Feature / input shift: input values and request payload ranges shifted upward or out of baseline bounds compared to reference traffic.
- Prediction shift: model prediction distribution changed alongside the shifted input batch.
- Actionable follow-up: inspect feature distributions, re-check preprocessing or model assumptions, and retrain or recalibrate when drift persists.
