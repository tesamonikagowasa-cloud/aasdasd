"""Halaman Evaluasi Model."""

from __future__ import annotations

import io

import joblib
import streamlit as st

from app import render_header
from src import config
from src.demo_dataset import is_demo_dataset
from src.evaluation import get_feature_importance, load_metrics_csv
from src.feature_extraction import FEATURE_LABELS, FEATURE_NAMES
from src.prediction import ModelNotAvailableError, load_model

render_header()
st.subheader("Evaluasi Model")

uploaded_model = st.file_uploader(
    "Import model Random Forest (.pkl)",
    type=["pkl"],
    help="Unggah model yang sudah dilatih agar bisa dipakai langsung pada aplikasi ini.",
)

if uploaded_model is not None:
    try:
        imported_model = joblib.load(uploaded_model)
        joblib.dump(imported_model, config.MODEL_PATH)
        st.success("Model berhasil diimpor dan menggantikan model aktif.")
        st.rerun()
    except Exception as exc:
        st.error(f"Model tidak valid untuk diimpor: {exc}")

try:
    model, info = load_model()
except ModelNotAvailableError as exc:
    st.error(str(exc))
    st.stop()

if info.get("is_demo_dataset") or is_demo_dataset():
    st.warning(
        "Model dilatih menggunakan **DATA DEMO**. Angka di bawah ini hanya untuk "
        "menguji jalannya aplikasi, bukan hasil **DATA PENELITIAN**."
    )

metrics = info.get("metrics", {})
if not metrics:
    st.error("Metrik evaluasi tidak ditemukan. Latih ulang model.")
    st.stop()


def card(label: str, value: float) -> str:
    return (
        f'<div class="pg-card"><div class="pg-card-label">{label}</div>'
        f'<div class="pg-card-value">{value * 100:.2f}%</div></div>'
    )


cols = st.columns(4)
for col, (key, title) in zip(
    cols,
    [("accuracy", "Accuracy"), ("precision", "Precision"), ("recall", "Recall"), ("f1_score", "F1-Score")],
):
    col.markdown(card(title, float(metrics.get(key, 0.0))), unsafe_allow_html=True)

st.caption(
    f"Dihitung dari {info.get('n_test', '-')} data testing (20%) dengan kelas positif "
    f"'{config.LABEL_PHISHING}'. Data training: {info.get('n_train', '-')}."
)

buffer = io.BytesIO()
joblib.dump(model, buffer)
buffer.seek(0)
st.download_button(
    "Export model saat ini (.pkl)",
    data=buffer,
    file_name="phishguard_model.pkl",
    mime="application/octet-stream",
)

metrics_table = load_metrics_csv()
if metrics_table is not None:
    st.markdown("#### Tabel Metrik")
    st.dataframe(metrics_table, width="stretch", hide_index=True)

st.divider()
left, right = st.columns(2)

with left:
    st.markdown("#### Confusion Matrix")
    if config.CONFUSION_MATRIX_PATH.exists():
        st.image(str(config.CONFUSION_MATRIX_PATH), width="stretch")
    else:
        st.info("Gambar confusion matrix belum tersedia. Latih ulang model.")

with right:
    st.markdown("#### Feature Importance")
    if config.FEATURE_IMPORTANCE_PATH.exists():
        st.image(str(config.FEATURE_IMPORTANCE_PATH), width="stretch")
    else:
        st.info("Gambar feature importance belum tersedia. Latih ulang model.")

st.divider()
st.markdown("#### Tabel Feature Importance")
try:
    importance = get_feature_importance(model, FEATURE_NAMES)
    importance.insert(1, "Nama Fitur", importance["Feature"].map(FEATURE_LABELS))
    importance["Importance"] = importance["Importance"].round(4)
    st.dataframe(importance, width="stretch", hide_index=True)
except ValueError as exc:
    st.error(str(exc))
