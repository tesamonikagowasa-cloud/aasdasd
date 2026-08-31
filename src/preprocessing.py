"""Preprocessing dataset dan teks email.

Semua fungsi pembersihan teks di sini dipakai ulang baik saat training
maupun saat pengguna memasukkan email baru, sehingga tidak terjadi
ketidakcocokan representasi data.
"""

from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Dict, Tuple

import pandas as pd
from bs4 import BeautifulSoup

from . import config


class DatasetError(Exception):
    """Kesalahan yang berkaitan dengan dataset."""


_WHITESPACE_RE = re.compile(r"\s+")


def _normalize_column_name(name: object) -> str:
    """Normalisasi nama kolom agar bisa menerima variasi huruf, spasi, dan underscore."""
    if name is None:
        return ""
    text = str(name).strip().lower().replace("-", "_").replace(" ", "_")
    text = re.sub(r"_+", "_", text)
    return text


def _coerce_dataset_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Mengubah kolom dataset ke format standar internal: id, email_text, label."""
    renamed = df.copy()
    rename_map: Dict[str, str] = {}

    for col in list(renamed.columns):
        key = _normalize_column_name(col)
        if key in {"id", "email_text", "label"}:
            rename_map[col] = key
        elif key == "body_email":
            rename_map[col] = "email_text"
        elif key in {"body", "message", "content", "email", "email_body", "text"}:
            rename_map[col] = "email_text"
        elif key in {"class", "target", "kategori", "result"}:
            rename_map[col] = "label"
        elif key in {"subject", "judul"}:
            rename_map[col] = "subject"
        elif key in {"url", "link", "website", "tautan"}:
            rename_map[col] = "url"

    if rename_map:
        renamed = renamed.rename(columns=rename_map)

    if "email_text" not in renamed.columns:
        subject_col = None
        body_col = None
        url_col = None

        for col in renamed.columns:
            key = _normalize_column_name(col)
            if key == "subject":
                subject_col = col
            elif key == "body_email" or key == "email_text":
                body_col = col
            elif key == "url":
                url_col = col

        if subject_col is not None or body_col is not None or url_col is not None:
            subject_text = renamed[subject_col].fillna("") if subject_col is not None else ""
            body_text = renamed[body_col].fillna("") if body_col is not None else ""
            url_text = renamed[url_col].fillna("") if url_col is not None else ""
            renamed["email_text"] = (
                subject_text.astype(str).str.strip() + "\n" +
                body_text.astype(str).str.strip() + "\n" +
                url_text.astype(str).str.strip()
            ).str.replace(r"\n\n+", "\n", regex=True).str.strip()

    if "id" not in renamed.columns and "ID" in renamed.columns:
        renamed = renamed.rename(columns={"ID": "id"})

    if "label" not in renamed.columns and "Label" in renamed.columns:
        renamed = renamed.rename(columns={"Label": "label"})

    if "id" not in renamed.columns and "index" in renamed.columns:
        renamed = renamed.rename(columns={"index": "id"})

    return renamed


def strip_html(text: str) -> str:
    """Menghapus tag HTML dari teks email (tanpa mengeksekusi apa pun)."""
    if "<" not in text:
        return text
    try:
        soup = BeautifulSoup(text, "html.parser")
        for tag in soup(["script", "style"]):
            tag.decompose()
        return soup.get_text(separator=" ")
    except Exception:
        return re.sub(r"<[^>]+>", " ", text)


def clean_text(text: str) -> str:
    """Membersihkan teks email menjadi teks polos yang rapi.

    Catatan: pembersihan ini TIDAK menghapus URL, karena URL merupakan
    bagian penting dari fitur deteksi phishing.
    """
    if text is None:
        return ""
    if not isinstance(text, str):
        text = str(text)

    text = html.unescape(text)
    text = strip_html(text)
    text = _WHITESPACE_RE.sub(" ", text)
    return text.strip()


def normalize_label(label: str) -> str:
    """Menormalkan penulisan label tanpa mengubah maknanya."""
    if not isinstance(label, str):
        return ""
    value = label.strip().lower().replace("_", "-").replace(" ", "-")
    if value in {"non-phishing", "nonphishing", "ham", "legitimate", "legit", "0"}:
        return config.LABEL_NON_PHISHING
    if value in {"phishing", "spam", "1"}:
        return config.LABEL_PHISHING
    return value


def validate_dataset_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Memastikan DataFrame memiliki kolom yang diperlukan dan mengembalikan versi yang siap diproses."""
    cleaned = _coerce_dataset_columns(df)
    normalized = {_normalize_column_name(c): c for c in cleaned.columns}
    missing = [c for c in config.REQUIRED_COLUMNS if c not in normalized]
    if missing:
        raise DatasetError(
            "Kolom dataset tidak sesuai. Kolom yang hilang: " + ", ".join(missing)
        )

    for canonical in config.REQUIRED_COLUMNS:
        if canonical not in cleaned.columns:
            cleaned[canonical] = cleaned[normalized[canonical]]

    cleaned = cleaned[config.REQUIRED_COLUMNS].copy()
    if cleaned.empty:
        raise DatasetError("Dataset kosong. Tambahkan data terlebih dahulu.")
    return cleaned


def load_dataset(path: Path | None = None) -> pd.DataFrame:
    """Membaca dataset CSV dan memvalidasi strukturnya."""
    dataset_path = Path(path) if path else config.DATASET_PATH

    if not dataset_path.exists():
        raise DatasetError(
            f"Dataset tidak ditemukan pada '{dataset_path}'. "
            "Letakkan file email_dataset.csv di folder dataset/."
        )

    try:
        df = pd.read_csv(dataset_path)
    except Exception as exc:  # pragma: no cover - bergantung file pengguna
        raise DatasetError(f"Dataset gagal dibaca: {exc}") from exc

    return validate_dataset_columns(df)


def preprocess_dataframe(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Membersihkan dataset dan mengembalikan ringkasan prosesnya."""
    report: Dict[str, int] = {"data_awal": len(df)}

    data = df.copy()
    data["label"] = data["label"].apply(normalize_label)

    # Missing value
    before = len(data)
    data = data.dropna(subset=["email_text", "label"])
    report["missing_dihapus"] = before - len(data)

    # Label tidak valid
    before = len(data)
    data = data[data["label"].isin(config.VALID_LABELS)]
    report["label_tidak_valid"] = before - len(data)

    # Pembersihan teks
    data["clean_text"] = data["email_text"].apply(clean_text)
    data = data[data["clean_text"].str.len() > 0]

    # Duplikat berdasarkan teks bersih
    before = len(data)
    data = data.drop_duplicates(subset=["clean_text"])
    report["duplikat_dihapus"] = before - len(data)

    data = data.reset_index(drop=True)

    if data.empty:
        raise DatasetError("Tidak ada data valid setelah preprocessing.")

    report["data_akhir"] = len(data)
    report["phishing"] = int((data["label"] == config.LABEL_PHISHING).sum())
    report["non_phishing"] = int((data["label"] == config.LABEL_NON_PHISHING).sum())
    return data, report


def load_and_preprocess(path: Path | None = None) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Gabungan pembacaan dataset dan preprocessing."""
    return preprocess_dataframe(load_dataset(path))


def build_email_document(
    body: str, sender: str = "", subject: str = "", url: str = ""
) -> str:
    """Menggabungkan bagian email menjadi satu dokumen untuk dianalisis."""
    parts = []
    if sender:
        parts.append(f"From: {sender}")
    if subject:
        parts.append(f"Subject: {subject}")
    if body:
        parts.append(body)
    if url:
        parts.append(url)
    return "\n".join(parts)
