"""Halaman Dashboard PHISHGUARD."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from app import render_header
from src import config
from src.demo_dataset import is_demo_dataset
from src.preprocessing import DatasetError, load_and_preprocess, validate_dataset_columns
from src.prediction import ModelNotAvailableError, load_model

render_header()
st.subheader("Dashboard")


def metric_card(label: str, value: str) -> str:
    return (
        f'<div class="pg-card"><div class="pg-card-label">{label}</div>'
        f'<div class="pg-card-value">{value}</div></div>'
    )


uploaded = st.file_uploader(
    "Upload dataset CSV untuk penggunaan nyata",
    type=["csv"],
    help="Dataset harus memiliki kolom id, email_text, dan label.",
)

if uploaded is not None:
    try:
        candidate = pd.read_csv(uploaded)
        validate_dataset_columns(candidate)
        dataset_target = config.DATASET_PATH
        dataset_target.parent.mkdir(parents=True, exist_ok=True)
        dataset_target.write_bytes(uploaded.getvalue())
        st.success(f"Dataset berhasil diunggah ke {dataset_target.name}.")
        st.info("Silakan jalankan ulang pelatihan model jika Anda ingin model baru dipakai.")
    except Exception as exc:
        st.error(str(exc))
        st.info("Format file yang cocok adalah CSV dengan kolom id, email_text, label. Jika file Anda menggunakan Subject/Body_Email/URL/Label, aplikasi akan otomatis menyesuaikannya.")

try:
    data, report = load_and_preprocess()
except DatasetError as exc:
    st.error(str(exc))
    st.info("Letakkan dataset pada dataset/email_dataset.csv atau unggah file CSV di panel di atas.")
    st.stop()

if is_demo_dataset():
    st.warning(
        "Dataset yang aktif adalah **DATA DEMO** sintetis. Hasil di halaman ini "
        "tidak boleh diklaim sebagai **DATA PENELITIAN**."
    )
else:
    st.success("Dataset yang aktif ditandai sebagai **DATA PENELITIAN**.")

cols = st.columns(3)
cols[0].markdown(metric_card("Total Data", f"{report['data_akhir']}"), unsafe_allow_html=True)
cols[1].markdown(metric_card("Phishing", f"{report['phishing']}"), unsafe_allow_html=True)
cols[2].markdown(metric_card("Non-Phishing", f"{report['non_phishing']}"), unsafe_allow_html=True)

st.markdown("")
left, right = st.columns([1, 1])

with left:
    st.markdown("#### Distribusi Label")
    distribution = pd.DataFrame(
        {
            "Label": [config.LABEL_PHISHING, config.LABEL_NON_PHISHING],
            "Jumlah": [report["phishing"], report["non_phishing"]],
        }
    )
    distribution["Persentase"] = (
        distribution["Jumlah"] / max(report["data_akhir"], 1) * 100
    ).round(2).astype(str) + "%"
    st.dataframe(distribution, width="stretch", hide_index=True)
    st.bar_chart(distribution.set_index("Label")["Jumlah"], color="#111111")

with right:
    st.markdown("#### Ringkasan Preprocessing")
    st.dataframe(
        pd.DataFrame(
            {
                "Tahap": [
                    "Data awal",
                    "Missing value dihapus",
                    "Label tidak valid dihapus",
                    "Duplikat dihapus",
                    "Data akhir",
                ],
                "Jumlah": [
                    report["data_awal"],
                    report["missing_dihapus"],
                    report["label_tidak_valid"],
                    report["duplikat_dihapus"],
                    report["data_akhir"],
                ],
            }
        ),
        width="stretch",
        hide_index=True,
    )

st.divider()
st.markdown("#### Status Model")

try:
    _, info = load_model()
except ModelNotAvailableError as exc:
    st.error(str(exc))
    st.info("Model belum tersedia. Metrik evaluasi akan muncul setelah pelatihan.")
else:
    st.write(
        f"Model **tersedia** · data training: {info.get('n_train', '-')} · "
        f"data testing: {info.get('n_test', '-')} · random_state: {info.get('random_state', '-')}"
    )
    metrics = info.get("metrics", {})
    if metrics:
        m = st.columns(4)
        for col, (key, title) in zip(
            m,
            [
                ("accuracy", "Accuracy"),
                ("precision", "Precision"),
                ("recall", "Recall"),
                ("f1_score", "F1-Score"),
            ],
        ):
            col.markdown(
                metric_card(title, f"{metrics.get(key, 0) * 100:.2f}%"),
                unsafe_allow_html=True,
            )
        st.caption(
            "Seluruh metrik dihitung dari prediksi model terhadap data testing (20%)."
        )
    else:
        st.info("Metrik evaluasi belum tersimpan. Latih ulang model.")
