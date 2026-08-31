"""PHISHGUARD - Sistem Deteksi Phishing Email Menggunakan Algoritma Random Forest.

Jalankan dengan:
    streamlit run app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src import config  # noqa: E402

st.set_page_config(
    page_title=f"{config.APP_NAME} - Deteksi Phishing Email",
    page_icon="🛡",
    layout="wide",
    initial_sidebar_state="expanded",
)

GLOBAL_STYLE = """
<style>
html, body, [class*="css"], .stMarkdown, .stTextInput, .stTextArea,
button, input, textarea, table, th, td {
    font-family: "Segoe UI", "Inter", "Times New Roman", serif !important;
}

:root {
    --bg: #f4f7fb;
    --panel: #ffffff;
    --line: #dfe7f1;
    --ink: #0f172a;
    --muted: #475569;
    --primary: #0f172a;
    --primary-soft: #e2e8f0;
    --accent: #1d4ed8;
    --success: #0f766e;
    --warning: #b45309;
    --danger: #991b1b;
}

html, body {
    background: linear-gradient(180deg, #f8fafc 0%, #eef4ff 100%);
    color: var(--ink);
}

[data-testid="stAppViewContainer"] {
    background: linear-gradient(180deg, #f8fafc 0%, #eef4ff 100%);
}

section[data-testid="stSidebar"] {
    background: #0f172a;
    border-right: 1px solid rgba(255,255,255,0.08);
}

section[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}

section[data-testid="stSidebar"] .st-emotion-cache-1y4p8pa {
    background: rgba(148,163,184,0.08);
}

.pg-header {
    border-bottom: 2px solid var(--line);
    padding: 1.2rem 0 0.9rem;
    margin-bottom: 1.2rem;
    background: linear-gradient(90deg, rgba(15,23,42,0.96), rgba(30,64,175,0.92));
    border-radius: 18px;
    padding-left: 1.4rem;
    padding-right: 1.4rem;
    box-shadow: 0 10px 20px rgba(15,23,42,0.08);
}

.pg-title {
    font-size: 2.3rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    margin: 0;
    color: #f8fafc;
}

.pg-subtitle {
    font-size: 1rem;
    font-weight: 500;
    margin: 0.45rem 0 0 0;
    color: rgba(255,255,255,0.9);
    line-height: 1.5;
}

.pg-card {
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 1rem 1.1rem;
    text-align: center;
    background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
    box-shadow: 0 4px 12px rgba(15,23,42,0.04);
    min-height: 120px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.pg-card .pg-card-label {
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-size: 0.72rem;
    color: var(--muted);
    margin-bottom: 0.4rem;
}

.pg-card .pg-card-value {
    font-size: 2rem;
    font-weight: 800;
    color: var(--ink);
}

.pg-result {
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 1.2rem 1.4rem;
    margin-top: 1rem;
    box-shadow: 0 8px 18px rgba(15,23,42,0.05);
}

.pg-result-phishing {
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    color: #f8fafc;
}

.pg-result-safe {
    background: linear-gradient(135deg, #ecfeff 0%, #eff6ff 100%);
    color: var(--ink);
}

.pg-result h2 {
    margin: 0;
    letter-spacing: 0.08em;
    font-size: 1.9rem;
}

.pg-note {
    font-size: 0.82rem;
    color: var(--muted);
    font-style: italic;
}

div.stButton > button {
    border: none;
    border-radius: 10px;
    background: linear-gradient(135deg, #111827 0%, #1d4ed8 100%);
    color: #ffffff;
    letter-spacing: 0.05em;
    font-weight: 700;
    padding: 0.6rem 1rem;
}

div.stButton > button:hover {
    background: linear-gradient(135deg, #1d4ed8 0%, #2563eb 100%);
    color: #ffffff;
}

.stProgress > div > div {
    background: linear-gradient(90deg, #0f172a 0%, #2563eb 100%);
}
</style>
"""


def render_header() -> None:
    """Judul aplikasi yang tampil di setiap halaman."""
    st.markdown(
        f"""
        <div class="pg-header">
            <p class="pg-title">{config.APP_NAME}</p>
            <p class="pg-subtitle">Sistem Deteksi Phishing Email<br/>
            Menggunakan Algoritma Random Forest</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


st.markdown(GLOBAL_STYLE, unsafe_allow_html=True)
config.ensure_project_ready()

PAGES = [
    st.Page("pages/dashboard.py", title="Dashboard", default=True),
    st.Page("pages/deteksi_email.py", title="Deteksi Email"),
    st.Page("pages/riwayat.py", title="Riwayat Deteksi"),
    st.Page("pages/evaluasi.py", title="Evaluasi Model"),
    st.Page("pages/tentang.py", title="Tentang"),
]

with st.sidebar:
    st.markdown(f"### {config.APP_NAME}")
    st.caption("Navigasi")

navigation = st.navigation(PAGES)

with st.sidebar:
    st.divider()
    st.caption("Random Forest · 80% Training / 20% Testing")

navigation.run()
