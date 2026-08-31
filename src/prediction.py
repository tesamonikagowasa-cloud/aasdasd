"""Prediksi email baru menggunakan model Random Forest tersimpan."""

from __future__ import annotations

import csv
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Dict, Optional

import joblib
import pandas as pd

from . import config
from .feature_extraction import FEATURE_LABELS, FEATURE_NAMES, extract_features
from .preprocessing import build_email_document

MAX_EMAIL_LENGTH = 50_000
MAX_FIELD_LENGTH = 500


class ModelNotAvailableError(Exception):
    """Model belum dilatih atau gagal dimuat."""


@lru_cache(maxsize=1)
def _load_artifacts(model_mtime: float, info_mtime: float):
    """Memuat model dan feature info (cache berdasarkan waktu modifikasi)."""
    model = joblib.load(config.MODEL_PATH)
    feature_info = joblib.load(config.FEATURE_INFO_PATH)
    return model, feature_info


def load_model():
    """Memuat model Random Forest beserta informasi fiturnya."""
    if not config.MODEL_PATH.exists() or not config.FEATURE_INFO_PATH.exists():
        raise ModelNotAvailableError(
            "Model belum tersedia. Jalankan 'python src/train_model.py' terlebih dahulu."
        )
    try:
        model, info = _load_artifacts(
            config.MODEL_PATH.stat().st_mtime, config.FEATURE_INFO_PATH.stat().st_mtime
        )
    except Exception as exc:
        raise ModelNotAvailableError(f"Model gagal dimuat: {exc}") from exc

    if list(info.get("feature_names", [])) != FEATURE_NAMES:
        raise ModelNotAvailableError(
            "Konfigurasi fitur berbeda dengan model tersimpan. Latih ulang model."
        )
    return model, info


def is_model_available() -> bool:
    """True bila model siap digunakan."""
    try:
        load_model()
        return True
    except ModelNotAvailableError:
        return False


def _sanitize(value: Optional[str], limit: int) -> str:
    if not value:
        return ""
    text = str(value).replace("\x00", "").strip()
    return text[:limit]


def predict_email(
    email_text: str,
    sender: str = "",
    subject: str = "",
    url: str = "",
) -> Dict[str, object]:
    """Memprediksi apakah email termasuk PHISHING atau NON-PHISHING."""
    body = _sanitize(email_text, MAX_EMAIL_LENGTH)
    if not body and not _sanitize(url, MAX_FIELD_LENGTH):
        raise ValueError("Isi email tidak boleh kosong.")

    document = build_email_document(
        body,
        _sanitize(sender, MAX_FIELD_LENGTH),
        _sanitize(subject, MAX_FIELD_LENGTH),
        _sanitize(url, MAX_FIELD_LENGTH),
    )

    model, info = load_model()

    try:
        features = extract_features(document)
    except ValueError as exc:
        raise ValueError(f"Fitur gagal diekstraksi: {exc}") from exc

    frame = pd.DataFrame([features], columns=FEATURE_NAMES)
    label = str(model.predict(frame)[0])

    probability: Optional[float] = None
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(frame)[0]
        classes = list(model.classes_)
        if label in classes:
            probability = float(proba[classes.index(label)])

    return {
        "label": label,
        "display_label": "PHISHING" if label == config.LABEL_PHISHING else "NON-PHISHING",
        "probability": probability,
        "features": dict(zip(FEATURE_NAMES, features)),
        "feature_labels": FEATURE_LABELS,
        "model_info": info,
    }


# --- Riwayat deteksi ---------------------------------------------------------

RIWAYAT_COLUMNS = ["tanggal", "subject", "hasil", "probabilitas"]


def save_history(
    subject: str, hasil: str, probability: Optional[float], path: Path | None = None
) -> Path:
    """Menyimpan ringkasan hasil deteksi (tanpa isi email lengkap)."""
    file_path = Path(path) if path else config.RIWAYAT_PATH
    file_path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not file_path.exists()

    row = [
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        _sanitize(subject, 200) or "(tanpa subject)",
        hasil,
        f"{probability * 100:.2f}%" if probability is not None else "-",
    ]
    with file_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        if is_new:
            writer.writerow(RIWAYAT_COLUMNS)
        writer.writerow(row)
    return file_path


def load_history(path: Path | None = None) -> pd.DataFrame:
    """Membaca riwayat deteksi; DataFrame kosong bila file belum ada."""
    file_path = Path(path) if path else config.RIWAYAT_PATH
    if not file_path.exists():
        return pd.DataFrame(columns=RIWAYAT_COLUMNS)
    try:
        df = pd.read_csv(file_path)
    except Exception:
        return pd.DataFrame(columns=RIWAYAT_COLUMNS)
    for col in RIWAYAT_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    return df[RIWAYAT_COLUMNS]


def clear_history(path: Path | None = None) -> bool:
    """Menghapus file riwayat deteksi."""
    file_path = Path(path) if path else config.RIWAYAT_PATH
    if file_path.exists():
        file_path.unlink()
        return True
    return False
