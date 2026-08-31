"""Ekstraksi 12 fitur deteksi phishing.

Urutan fitur BERSIFAT TETAP. Jangan mengubah urutan atau jumlah fitur
setelah model dilatih, karena model bergantung pada posisi kolom.
"""

from __future__ import annotations

import math
import re
from typing import Callable, Dict, List

import numpy as np
import pandas as pd
import tldextract

from .preprocessing import clean_text

# tldextract tanpa akses jaringan (memakai snapshot bawaan)
_EXTRACT = tldextract.TLDExtract(suffix_list_urls=())

URL_RE = re.compile(r"https?://[^\s<>\"')]+|www\.[^\s<>\"')]+", re.IGNORECASE)
IP_URL_RE = re.compile(r"https?://(?:\d{1,3}\.){3}\d{1,3}", re.IGNORECASE)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")

SUSPICIOUS_WORDS = [
    "verify", "verification", "account", "suspend", "suspended", "password",
    "login", "sign in", "bank", "credit card", "ssn", "invoice", "payment",
    "billing", "confirm", "update your", "security alert", "unusual activity",
    "verifikasi", "kata sandi", "rekening", "pemblokiran", "tagihan",
]

URGENCY_WORDS = [
    "urgent", "immediately", "act now", "within 24 hours", "final notice",
    "expire", "expires", "last warning", "limited time", "asap",
    "segera", "sekarang juga", "kedaluwarsa", "peringatan terakhir", "batas waktu",
]

SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd", "buff.ly",
    "cutt.ly", "rebrand.ly", "shorturl.at", "s.id", "bit.do",
}

FREE_MAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "aol.com",
    "mail.com", "yandex.com", "protonmail.com", "gmx.com",
}


def _find_urls(text: str) -> List[str]:
    return URL_RE.findall(text)


# --- Fitur individual (satu fungsi per fitur) --------------------------------

def f01_jumlah_url(text: str) -> float:
    """Jumlah URL yang terdapat pada email."""
    return float(len(_find_urls(text)))


def f02_url_berbasis_ip(text: str) -> float:
    """Jumlah URL yang menggunakan alamat IP, bukan nama domain."""
    return float(len(IP_URL_RE.findall(text)))


def f03_url_terpanjang(text: str) -> float:
    """Panjang karakter URL terpanjang pada email."""
    urls = _find_urls(text)
    return float(max((len(u) for u in urls), default=0))


def f04_simbol_at_pada_url(text: str) -> float:
    """Jumlah URL yang mengandung simbol '@' (teknik penyamaran tujuan)."""
    return float(sum(1 for u in _find_urls(text) if "@" in u))


def f05_jumlah_subdomain(text: str) -> float:
    """Rata-rata jumlah subdomain pada URL email."""
    urls = _find_urls(text)
    if not urls:
        return 0.0
    counts = []
    for url in urls:
        sub = _EXTRACT(url).subdomain
        counts.append(len([p for p in sub.split(".") if p]))
    return float(np.mean(counts))


def f06_rasio_https(text: str) -> float:
    """Proporsi URL yang menggunakan HTTPS (0-1)."""
    urls = _find_urls(text)
    if not urls:
        return 0.0
    secure = sum(1 for u in urls if u.lower().startswith("https://"))
    return round(secure / len(urls), 4)


def f07_url_pemendek(text: str) -> float:
    """Jumlah URL yang menggunakan layanan pemendek tautan."""
    total = 0
    for url in _find_urls(text):
        ext = _EXTRACT(url)
        domain = ".".join(p for p in (ext.domain, ext.suffix) if p).lower()
        if domain in SHORTENER_DOMAINS:
            total += 1
    return float(total)


def f08_jumlah_domain_unik(text: str) -> float:
    """Jumlah domain berbeda yang dirujuk di dalam email."""
    domains = set()
    for url in _find_urls(text):
        ext = _EXTRACT(url)
        domain = ".".join(p for p in (ext.domain, ext.suffix) if p).lower()
        if domain:
            domains.add(domain)
    return float(len(domains))


def f09_kata_mencurigakan(text: str) -> float:
    """Jumlah kemunculan kata kunci mencurigakan (kredensial, finansial)."""
    lowered = text.lower()
    return float(sum(lowered.count(word) for word in SUSPICIOUS_WORDS))


def f10_kata_urgensi(text: str) -> float:
    """Jumlah kemunculan kata bernuansa desakan waktu."""
    lowered = text.lower()
    return float(sum(lowered.count(word) for word in URGENCY_WORDS))


def f11_rasio_huruf_kapital(text: str) -> float:
    """Proporsi huruf kapital terhadap seluruh huruf (0-1)."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    upper = sum(1 for c in letters if c.isupper())
    return round(upper / len(letters), 4)


def f12_panjang_email(text: str) -> float:
    """Panjang email dalam skala logaritmik (log1p jumlah karakter)."""
    return round(math.log1p(len(text)), 4)


# --- Registrasi fitur (URUTAN TETAP) -----------------------------------------

FEATURE_FUNCTIONS: List[tuple[str, str, Callable[[str], float]]] = [
    ("jumlah_url", "Jumlah URL", f01_jumlah_url),
    ("url_berbasis_ip", "URL Berbasis Alamat IP", f02_url_berbasis_ip),
    ("panjang_url_maks", "Panjang URL Terpanjang", f03_url_terpanjang),
    ("simbol_at_url", "Simbol '@' pada URL", f04_simbol_at_pada_url),
    ("jumlah_subdomain", "Rata-rata Jumlah Subdomain", f05_jumlah_subdomain),
    ("rasio_https", "Rasio URL HTTPS", f06_rasio_https),
    ("url_pemendek", "URL Pemendek Tautan", f07_url_pemendek),
    ("domain_unik", "Jumlah Domain Unik", f08_jumlah_domain_unik),
    ("kata_mencurigakan", "Kata Kunci Mencurigakan", f09_kata_mencurigakan),
    ("kata_urgensi", "Kata Bernuansa Urgensi", f10_kata_urgensi),
    ("rasio_kapital", "Rasio Huruf Kapital", f11_rasio_huruf_kapital),
    ("panjang_email", "Panjang Email (log)", f12_panjang_email),
]

FEATURE_NAMES: List[str] = [name for name, _, _ in FEATURE_FUNCTIONS]
FEATURE_LABELS: Dict[str, str] = {name: label for name, label, _ in FEATURE_FUNCTIONS}
FEATURE_DESCRIPTIONS: Dict[str, str] = {
    name: (func.__doc__ or "").strip().split("\n")[0]
    for name, _, func in FEATURE_FUNCTIONS
}
N_FEATURES: int = len(FEATURE_FUNCTIONS)


def extract_features(email_text: str) -> List[float]:
    """Mengubah satu email menjadi vektor 12 fitur numerik."""
    text = clean_text(email_text)
    if not text:
        raise ValueError("Teks email kosong sehingga fitur tidak dapat diekstraksi.")
    return [float(func(text)) for _, _, func in FEATURE_FUNCTIONS]


def extract_features_dict(email_text: str) -> Dict[str, float]:
    """Versi dictionary dari extract_features (nama fitur -> nilai)."""
    return dict(zip(FEATURE_NAMES, extract_features(email_text)))


def build_feature_matrix(texts: "pd.Series | List[str]") -> pd.DataFrame:
    """Membangun matriks fitur untuk sekumpulan email."""
    rows = [extract_features(t) for t in texts]
    return pd.DataFrame(rows, columns=FEATURE_NAMES)


def get_feature_info() -> Dict[str, object]:
    """Informasi fitur yang disimpan ke model/feature_info.pkl."""
    return {
        "feature_names": FEATURE_NAMES,
        "feature_labels": FEATURE_LABELS,
        "feature_descriptions": FEATURE_DESCRIPTIONS,
        "n_features": N_FEATURES,
        "version": 1,
    }
