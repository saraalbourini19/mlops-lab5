"""Generate sample drift data and an Evidently DataDriftPreset HTML report.

Supports Evidently 0.7.23, where ``Report.run()`` returns a Snapshot object
that owns ``save_html()``. Older versions that expose ``save_html()`` on the
Report object are also supported as a fallback.

Outputs (created in the current working directory by default):
- reference_requests.csv
- shifted_requests.csv
- evidently-drift-report.html

Usage:
    python generate_drift_report.py
    python generate_drift_report.py --output-dir .
"""

from __future__ import annotations

import argparse
import importlib
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


def _import_first_available(
    candidates: list[tuple[str, str]],
) -> Any:
    """Import the first available class from a list of (module, attribute) pairs."""
    errors: list[str] = []
    for module_name, attribute_name in candidates:
        try:
            module = importlib.import_module(module_name)
            return getattr(module, attribute_name)
        except (ImportError, AttributeError) as exc:
            errors.append(f"{module_name}.{attribute_name}: {exc}")

    raise ImportError(
        "Could not import the required Evidently class. Tried:\n  "
        + "\n  ".join(errors)
    )


def _load_evidently_classes() -> tuple[Any, Any]:
    """Load Report and DataDriftPreset across Evidently API versions."""
    data_drift_preset = _import_first_available(
        [
            ("evidently.presets", "DataDriftPreset"),
            ("evidently.legacy.metric_preset", "DataDriftPreset"),
            ("evidently.metric_preset", "DataDriftPreset"),
        ]
    )
    report_class = _import_first_available(
        [
            ("evidently.core.report", "Report"),
            ("evidently", "Report"),
            ("evidently.report", "Report"),
        ]
    )
    return report_class, data_drift_preset


def _run_report(report: Any, reference_df: pd.DataFrame, shifted_df: pd.DataFrame) -> Any:
    """Run the report using an argument style supported by the installed Evidently."""
    errors: list[str] = []
    attempts = [
        (
            "run(current_data, reference_data)",
            lambda: report.run(shifted_df, reference_df),
        ),
        (
            "run(current_data=..., reference_data=...)",
            lambda: report.run(current_data=shifted_df, reference_data=reference_df),
        ),
        (
            "run(reference_data=..., current_data=...)",
            lambda: report.run(reference_data=reference_df, current_data=shifted_df),
        ),
        (
            "run(reference_data, current_data)",
            lambda: report.run(reference_df, shifted_df),
        ),
    ]

    for label, run_call in attempts:
        try:
            return run_call()
        except TypeError as exc:
            errors.append(f"{label}: {exc}")

    raise RuntimeError(
        "Could not run the Evidently report with any supported argument style.\n  "
        + "\n  ".join(errors)
    )


def build_reference_data(rng: np.random.Generator, rows: int = 500) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "feature_1": rng.normal(loc=0.0, scale=1.0, size=rows),
            "feature_2": rng.normal(loc=10.0, scale=2.0, size=rows),
            "feature_3": rng.uniform(low=0.0, high=1.0, size=rows),
            "prediction": rng.choice([0, 1], size=rows, p=[0.65, 0.35]),
        }
    )


def build_shifted_data(rng: np.random.Generator, rows: int = 500) -> pd.DataFrame:
    # Deliberate distribution shift to make drift visible in the Evidently report.
    return pd.DataFrame(
        {
            "feature_1": rng.normal(loc=1.5, scale=1.5, size=rows),
            "feature_2": rng.normal(loc=14.0, scale=3.0, size=rows),
            "feature_3": rng.uniform(low=0.4, high=1.4, size=rows),
            "prediction": rng.choice([0, 1], size=rows, p=[0.30, 0.70]),
        }
    )


def generate_drift_report(output_dir: Path) -> tuple[Path, Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    reference_path = output_dir / "reference_requests.csv"
    shifted_path = output_dir / "shifted_requests.csv"
    report_path = output_dir / "evidently-drift-report.html"

    rng = np.random.default_rng(42)
    reference_df = build_reference_data(rng)
    shifted_df = build_shifted_data(rng)

    reference_df.to_csv(reference_path, index=False)
    shifted_df.to_csv(shifted_path, index=False)

    report_class, data_drift_preset = _load_evidently_classes()
    report = report_class(metrics=[data_drift_preset()])

    # Evidently 0.7+ returns a Snapshot from run(); older versions return None
    # and keep save_html() on the Report instance.
    result = _run_report(report, reference_df, shifted_df)

    if hasattr(result, "save_html"):
        result.save_html(str(report_path))
    elif hasattr(report, "save_html"):
        report.save_html(str(report_path))
    else:
        raise RuntimeError(
            "Neither the object returned by Report.run() nor the Report instance "
            f"({report_class!r}) provides save_html()."
        )

    return reference_path, shifted_path, report_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate sample Evidently drift report files.")
    parser.add_argument(
        "--output-dir",
        default=".",
        help="Directory to write reference_requests.csv, shifted_requests.csv, and evidently-drift-report.html",
    )
    args = parser.parse_args()

    reference_path, shifted_path, report_path = generate_drift_report(Path(args.output_dir))
    print(f"Wrote reference data: {reference_path}")
    print(f"Wrote shifted data:   {shifted_path}")
    print(f"Wrote Evidently HTML: {report_path}")


if __name__ == "__main__":
    main()
