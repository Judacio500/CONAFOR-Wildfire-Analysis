"""Reproduce the archived cause classifier and evaluate it against baselines."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed" / "Completo.csv.gz"
CLASSES = {
    0: "Agricultural activities",
    1: "Livestock activities",
    2: "Human-related causes",
    3: "Hunters",
    4: "Intentional",
    5: "Natural",
}
FEATURES = ["Longitud", "Latitud", "lli", "Mes", "Vegetación", "Estado"]


def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = {"Latitud", "Longitud", "Fecha Inicio", "Mes", "Vegetación", "Estado", "Causa"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    df["Fecha Inicio"] = pd.to_datetime(df["Fecha Inicio"], errors="raise")
    if df["Fecha Inicio"].isna().any():
        raise ValueError("Missing incident dates")
    for col in required - {"Fecha Inicio"}:
        df[col] = pd.to_numeric(df[col], errors="raise")
    if not np.isfinite(df[list(required - {"Fecha Inicio"})].to_numpy(dtype=float)).all():
        raise ValueError("Non-finite input values")
    if not df["Causa"].isin(CLASSES).all():
        raise ValueError("Expected cause IDs 0–5")
    if not (df["Mes"] == df["Fecha Inicio"].dt.month).all():
        raise ValueError("Month and incident date disagree")
    if not df["Latitud"].between(-90, 90).all() or not df["Longitud"].between(-180, 180).all():
        raise ValueError("Invalid geographic coordinates")
    df["lli"] = df["Latitud"] * df["Longitud"]
    return df


def describe_prediction(y_true, y_pred) -> dict:
    labels = list(CLASSES)
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, labels=labels, average="macro", zero_division=0)),
        "classification_report": classification_report(
            y_true, y_pred, labels=labels, target_names=list(CLASSES.values()),
            output_dict=True, zero_division=0,
        ),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=labels).tolist(),
        "samples": int(len(y_true)),
    }


def forest():
    return RandomForestClassifier(
        max_depth=13, min_samples_split=10, n_estimators=100,
        random_state=0, n_jobs=-1,
    )


def run_evaluation(data: pd.DataFrame) -> dict:
    years = data["Fecha Inicio"].dt.year
    history = data.loc[years < 2024]
    holdout = data.loc[years == 2024]
    if len(history) < 2 or holdout.empty:
        raise ValueError("Expected both pre-2024 and 2024 incident records")
    if set(history["Causa"].unique()) != set(CLASSES):
        raise ValueError("Historical sample must contain all six target classes")

    X = history[FEATURES]
    y = history["Causa"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=0,
    )
    model = forest().fit(X_train, y_train)
    dummy = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
    a = describe_prediction(y_test, model.predict(X_test))
    b = describe_prediction(y_test, dummy.predict(X_test))
    c = describe_prediction(holdout["Causa"], model.predict(holdout[FEATURES]))
    d = describe_prediction(holdout["Causa"], dummy.predict(holdout[FEATURES]))

    # Refit the same specification on all available historical observations.
    model_full = forest().fit(X, y)
    dummy_full = DummyClassifier(strategy="most_frequent").fit(X, y)
    e = describe_prediction(holdout["Causa"], model_full.predict(holdout[FEATURES]))
    f = describe_prediction(holdout["Causa"], dummy_full.predict(holdout[FEATURES]))
    return {
        "versions": {"pandas": pd.__version__, "numpy": np.__version__, "scikit_learn": sklearn.__version__},
        "labels": CLASSES,
        "features": FEATURES,
        "data": {
            "rows": int(len(data)),
            "historical_rows": int(len(history)),
            "holdout_rows": int(len(holdout)),
            "random_train_rows": int(len(X_train)),
            "random_test_rows": int(len(X_test)),
            "year_counts": {int(k): int(v) for k, v in years.value_counts().sort_index().items()},
            "class_counts": {int(k): int(v) for k, v in data["Causa"].value_counts().sort_index().items()},
        },
        "random_historical_test": {"random_forest": a, "majority_baseline": b},
        "2024_original_training_split": {"random_forest": c, "majority_baseline": d},
        "2024_full_historical_training": {"random_forest": e, "majority_baseline": f},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--output", type=Path, help="Optional JSON metrics file")
    args = parser.parse_args()
    report = run_evaluation(load_data(args.data))
    print(f"Records: {report['data']['rows']:,}; historical: {report['data']['historical_rows']:,}; 2024: {report['data']['holdout_rows']:,}")
    for key in ("random_historical_test", "2024_original_training_split", "2024_full_historical_training"):
        print(f"\n{key}")
        for name, m in report[key].items():
            print(f"  {name:18s}  accuracy={m['accuracy']:.4f}  macro F1={m['macro_f1']:.4f}  n={m['samples']:,}")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
