"""Evaluasi model Random Forest.

Seluruh metrik dihitung dari prediksi model terhadap data testing.
Tidak ada nilai yang ditulis manual.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Sequence

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

from . import config


def compute_metrics(y_true: Sequence[str], y_pred: Sequence[str]) -> Dict[str, float]:
    """Menghitung accuracy, precision, recall, dan F1-score."""
    positive = config.LABEL_PHISHING
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, pos_label=positive, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, pos_label=positive, zero_division=0)),
        "f1_score": float(f1_score(y_true, y_pred, pos_label=positive, zero_division=0)),
    }


def metrics_to_dataframe(metrics: Dict[str, float]) -> pd.DataFrame:
    """Mengubah dictionary metrik menjadi tabel."""
    label = {
        "accuracy": "Accuracy",
        "precision": "Precision",
        "recall": "Recall",
        "f1_score": "F1-Score",
    }
    rows = [
        {"Metrik": label.get(k, k), "Nilai": round(v, 4), "Persentase": f"{v * 100:.2f}%"}
        for k, v in metrics.items()
        if k in label
    ]
    return pd.DataFrame(rows)


def save_confusion_matrix(
    y_true: Sequence[str],
    y_pred: Sequence[str],
    output_path: Path | None = None,
) -> Path:
    """Membuat dan menyimpan gambar confusion matrix."""
    path = Path(output_path) if output_path else config.CONFUSION_MATRIX_PATH
    path.parent.mkdir(parents=True, exist_ok=True)

    labels = config.VALID_LABELS
    cm = confusion_matrix(y_true, y_pred, labels=labels)

    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Greys",
        cbar=False,
        linewidths=0.6,
        linecolor="black",
        xticklabels=labels,
        yticklabels=labels,
        ax=ax,
    )
    ax.set_xlabel("Prediksi")
    ax.set_ylabel("Aktual")
    ax.set_title("Confusion Matrix - Random Forest")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def get_confusion_dataframe(y_true: Sequence[str], y_pred: Sequence[str]) -> pd.DataFrame:
    """Confusion matrix dalam bentuk tabel."""
    labels = config.VALID_LABELS
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    return pd.DataFrame(
        cm,
        index=[f"Aktual: {l}" for l in labels],
        columns=[f"Prediksi: {l}" for l in labels],
    )


def get_feature_importance(model, feature_names: List[str]) -> pd.DataFrame:
    """Tabel feature importance terurut dari terbesar ke terkecil."""
    importances = getattr(model, "feature_importances_", None)
    if importances is None:
        raise ValueError("Model tidak menyediakan feature importance.")
    df = pd.DataFrame({"Feature": feature_names, "Importance": importances})
    return df.sort_values("Importance", ascending=False).reset_index(drop=True)


def save_feature_importance(
    model, feature_names: List[str], output_path: Path | None = None
) -> Path:
    """Membuat dan menyimpan grafik feature importance."""
    path = Path(output_path) if output_path else config.FEATURE_IMPORTANCE_PATH
    path.parent.mkdir(parents=True, exist_ok=True)

    df = get_feature_importance(model, feature_names).sort_values("Importance")

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.barh(df["Feature"], df["Importance"], color="#222222")
    ax.set_xlabel("Importance")
    ax.set_title("Feature Importance - Random Forest")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def save_metrics_csv(
    metrics: Dict[str, float], output_path: Path | None = None
) -> Path:
    """Menyimpan metrik evaluasi ke CSV."""
    path = Path(output_path) if output_path else config.EVALUASI_CSV_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    metrics_to_dataframe(metrics).to_csv(path, index=False)
    return path


def load_metrics_csv(path: Path | None = None) -> pd.DataFrame | None:
    """Membaca metrik evaluasi yang tersimpan, None bila belum ada."""
    file_path = Path(path) if path else config.EVALUASI_CSV_PATH
    if not file_path.exists():
        return None
    try:
        return pd.read_csv(file_path)
    except Exception:
        return None
