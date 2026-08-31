"""Pembuat dataset DEMO.

PERINGATAN: Dataset yang dihasilkan modul ini adalah DATA DEMO sintetis
yang hanya dipakai untuk menguji apakah aplikasi berjalan. Data ini
BUKAN DATA PENELITIAN dan hasil evaluasinya tidak boleh diklaim sebagai
hasil penelitian.
"""

from __future__ import annotations

import random
from pathlib import Path

import pandas as pd

from . import config

DEMO_MARKER_FILE = "DEMO_DATA.txt"

_PHISH_SUBJECTS = [
    "URGENT: Your account will be suspended",
    "Verifikasi rekening Anda sekarang juga",
    "Final Notice: Unusual activity detected",
    "Konfirmasi pembayaran tagihan Anda",
    "Security Alert - Password expires in 24 hours",
    "You have won a prize! Claim immediately",
]

_PHISH_BODIES = [
    "Dear customer, we detected unusual activity on your account. Please verify "
    "your login and password immediately or your account will be suspended.",
    "Nasabah yang terhormat, rekening Anda akan diblokir. Segera lakukan "
    "verifikasi data dan kata sandi melalui tautan berikut sebelum batas waktu.",
    "Your billing information is invalid. Update your credit card details within "
    "24 hours to avoid service interruption. This is your last warning.",
    "We could not process your payment. Confirm your bank account now to keep "
    "your subscription active. Act now, this link expires soon.",
]

_PHISH_URLS = [
    "http://192.168.10.24/secure-login/verify.php",
    "http://bit.ly/2xVerifyNow",
    "http://login.secure-update.account-verify.co/session?id=8812",
    "http://paypa1-support.verify-account.tk/login@confirm",
    "http://tinyurl.com/bank-verify-id",
    "http://203.0.113.55/update/billing/index.html",
    "http://secure.appleid.apple.com.verify-login.ru/reset",
]

_HAM_SUBJECTS = [
    "Notulen rapat mingguan tim",
    "Invoice #2201 attached",
    "Re: Jadwal presentasi hari Kamis",
    "Laporan progres proyek",
    "Newsletter bulan ini",
    "Undangan seminar kampus",
]

_HAM_BODIES = [
    "Halo, terlampir notulen rapat kemarin. Mohon dicek dan beri masukan bila "
    "ada bagian yang perlu diperbaiki. Terima kasih.",
    "Hi team, please find the meeting agenda below. We will discuss the sprint "
    "plan and the release checklist tomorrow morning.",
    "Selamat pagi Pak, saya kirimkan laporan progres proyek minggu ini. "
    "Dokumen lengkap tersedia di portal internal kami.",
    "Thanks for your message. I have reviewed the document and added a few "
    "comments. Let me know if you need anything else.",
]

_HAM_URLS = [
    "https://docs.google.com/document/d/1abc/edit",
    "https://github.com/organisasi/proyek/pull/42",
    "https://www.kampus.ac.id/agenda/seminar",
    "https://intranet.perusahaan.co.id/laporan",
    "",
    "",
]


def _compose(sender: str, subject: str, body: str, url: str) -> str:
    parts = [f"From: {sender}", f"Subject: {subject}", body]
    if url:
        parts.append(f"Silakan lihat: {url}")
    return "\n".join(parts)


def generate_demo_dataframe(n_per_class: int = 250, seed: int = 42) -> pd.DataFrame:
    """Menghasilkan dataset DEMO seimbang secara sintetis."""
    rng = random.Random(seed)
    rows = []
    idx = 1

    for _ in range(n_per_class):
        subject = rng.choice(_PHISH_SUBJECTS)
        body = rng.choice(_PHISH_BODIES)
        urls = " ".join(rng.sample(_PHISH_URLS, rng.randint(1, 3)))
        sender = rng.choice(
            ["security@paypa1-alerts.com", "no-reply@bank-verify.tk",
             "support@account-update.ru", "admin@secure-mail.gq"]
        )
        if rng.random() < 0.4:
            body = body.upper()
        text = _compose(sender, subject, f"{body} {rng.random():.6f}", urls)
        rows.append({"id": idx, "email_text": text, "label": config.LABEL_PHISHING})
        idx += 1

    for _ in range(n_per_class):
        subject = rng.choice(_HAM_SUBJECTS)
        body = rng.choice(_HAM_BODIES)
        url = rng.choice(_HAM_URLS)
        sender = rng.choice(
            ["rekan@kampus.ac.id", "tim@perusahaan.co.id",
             "newsletter@komunitas.org", "dosen@kampus.ac.id"]
        )
        text = _compose(sender, subject, f"{body} {rng.random():.6f}", url)
        rows.append({"id": idx, "email_text": text, "label": config.LABEL_NON_PHISHING})
        idx += 1

    rng.shuffle(rows)
    for new_id, row in enumerate(rows, start=1):
        row["id"] = new_id
    return pd.DataFrame(rows, columns=config.REQUIRED_COLUMNS)


def create_demo_dataset(path: Path | None = None, overwrite: bool = False) -> Path:
    """Menulis dataset DEMO ke disk bila belum tersedia."""
    target = Path(path) if path else config.DATASET_PATH
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.exists() and not overwrite:
        return target

    generate_demo_dataframe().to_csv(target, index=False)
    (target.parent / DEMO_MARKER_FILE).write_text(
        "Dataset pada folder ini adalah DATA DEMO sintetis.\n"
        "Ganti email_dataset.csv dengan DATA PENELITIAN Anda, lalu hapus file ini.\n",
        encoding="utf-8",
    )
    return target


def is_demo_dataset(path: Path | None = None) -> bool:
    """True bila dataset aktif masih berupa DATA DEMO."""
    target = Path(path) if path else config.DATASET_PATH
    return (target.parent / DEMO_MARKER_FILE).exists()
