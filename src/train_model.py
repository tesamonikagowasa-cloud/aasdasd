"""Pelatihan model Random Forest untuk deteksi phishing email.

Jalankan dari root proyek:
    python src/train_model.py
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

# Memungkinkan eksekusi langsung: python src/train_model.py
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from src import config, evaluation
    from src.demo_dataset import create_demo_dataset, is_demo_dataset
    from src.feature_extraction import FEATURE_NAMES, build_feature_matrix, get_feature_info
    from src.preprocessing import load_and_preprocess
else:  # pragma: no cover
    from . import config, evaluation
    from .demo_dataset import create_demo_dataset, is_demo_dataset
    from .feature_extraction import FEATURE_NAMES, build_feature_matrix, get_feature_info
    from .preprocessing import load_and_preprocess


def train(dataset_path: Path | None = None, verbose: bool = True) -> Dict[str, object]:
    """Melatih Random Forest dan menyimpan model beserta artefak evaluasi."""
    config.ensure_directories()

    path = Path(dataset_path) if dataset_path else config.DATASET_PATH
    if not path.exists():
        create_demo_dataset(path)
        if verbose:
            print("[INFO] Dataset tidak ditemukan. Dataset DEMO dibuat otomatis.")

    data, report = load_and_preprocess(path)

    if verbose:
        print("=== PREPROCESSING ===")
        for key, value in report.items():
            print(f"  {key:<20}: {value}")

    X = build_feature_matrix(data["clean_text"])
    y = data["label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=config.TEST_SIZE,
        random_state=config.RANDOM_STATE,
        stratify=y,
    )

    model = RandomForestClassifier(
        n_estimators=config.N_ESTIMATORS,
        random_state=config.RANDOM_STATE,
        n_jobs=-1,
        class_weight="balanced",
    )
    model.fit(X_train, y_train)  # hanya data training

    y_pred = model.predict(X_test)
    metrics = evaluation.compute_metrics(y_test, y_pred)

    joblib.dump(model, config.MODEL_PATH)

    feature_info = get_feature_info()
    feature_info.update(
        {
            "metrics": metrics,
            "n_train": int(len(X_train)),
            "n_test": int(len(X_test)),
            "test_size": config.TEST_SIZE,
            "random_state": config.RANDOM_STATE,
            "dataset_path": str(path),
            "is_demo_dataset": is_demo_dataset(path),
            "class_distribution": {
                "phishing": report["phishing"],
                "non-phishing": report["non_phishing"],
            },
        }
    )
    joblib.dump(feature_info, config.FEATURE_INFO_PATH)

    evaluation.save_confusion_matrix(y_test, y_pred)
    evaluation.save_feature_importance(model, FEATURE_NAMES)
    evaluation.save_metrics_csv(metrics)

    if verbose:
        print("\n=== TRAINING ===")
        print(f"  Data training      : {len(X_train)}")
        print(f"  Data testing       : {len(X_test)}")
        print("\n=== EVALUASI (data testing) ===")
        for key, value in metrics.items():
            print(f"  {key:<12}: {value:.4f}")
        print(f"\nModel disimpan  : {config.MODEL_PATH}")
        print(f"Feature info    : {config.FEATURE_INFO_PATH}")
        print(f"Hasil evaluasi  : {config.HASIL_DIR}")
        if feature_info["is_demo_dataset"]:
            print("\n[PERINGATAN] Pelatihan memakai DATA DEMO, bukan DATA PENELITIAN.")

    return {"model": model, "metrics": metrics, "report": report}


def main() -> int:
    try:
        train()
    except Exception as exc:
        print(f"[ERROR] Pelatihan gagal: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
