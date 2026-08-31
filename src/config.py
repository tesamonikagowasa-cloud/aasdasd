"""Konfigurasi terpusat PHISHGUARD."""

from pathlib import Path

BASE_DIR: Path = Path(__file__).resolve().parent.parent

DATASET_DIR: Path = BASE_DIR / "dataset"
MODEL_DIR: Path = BASE_DIR / "model"
HASIL_DIR: Path = BASE_DIR / "hasil"

DATASET_PATH: Path = DATASET_DIR / "email_dataset.csv"
MODEL_PATH: Path = MODEL_DIR / "random_forest.pkl"
FEATURE_INFO_PATH: Path = MODEL_DIR / "feature_info.pkl"

CONFUSION_MATRIX_PATH: Path = HASIL_DIR / "confusion_matrix.png"
FEATURE_IMPORTANCE_PATH: Path = HASIL_DIR / "feature_importance.png"
EVALUASI_CSV_PATH: Path = HASIL_DIR / "hasil_evaluasi.csv"
RIWAYAT_PATH: Path = HASIL_DIR / "riwayat_deteksi.csv"

# Kolom wajib pada dataset
REQUIRED_COLUMNS = ["id", "email_text", "label"]

LABEL_PHISHING = "phishing"
LABEL_NON_PHISHING = "non-phishing"
VALID_LABELS = [LABEL_PHISHING, LABEL_NON_PHISHING]

# Parameter penelitian
TEST_SIZE: float = 0.20
RANDOM_STATE: int = 42
N_ESTIMATORS: int = 200

APP_NAME = "PHISHGUARD"
APP_SUBTITLE = "Sistem Deteksi Phishing Email Menggunakan Algoritma Random Forest"


def ensure_directories() -> None:
    """Membuat folder yang dibutuhkan bila belum ada."""
    for folder in (DATASET_DIR, MODEL_DIR, HASIL_DIR):
        folder.mkdir(parents=True, exist_ok=True)


def ensure_project_ready() -> None:
    """Membuat dataset DEMO dan model bila belum ada agar aplikasi siap tampil."""
    ensure_directories()

    from .demo_dataset import create_demo_dataset

    if not DATASET_PATH.exists():
        create_demo_dataset(DATASET_PATH)

    if MODEL_PATH.exists() and FEATURE_INFO_PATH.exists():
        return

    from .train_model import train

    train(DATASET_PATH, verbose=False)
