"""
utils.py
Fungsi bantu: logging seragam, penyimpanan CSV, dan request HTTP
dengan mekanisme retry + delay agar tahan terhadap gangguan jaringan
atau pembatasan rate oleh server.
"""

import csv
import logging
import os
import time

import requests

from config import (
    DEFAULT_HEADERS,
    MAX_RETRY,
    OUTPUT_DIR,
    REQUEST_DELAY,
    REQUEST_TIMEOUT,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


log = get_logger("utils")


def fetch_html(url: str, session: requests.Session | None = None) -> str | None:
    """
    Mengambil HTML dari sebuah URL dengan retry otomatis.
    Mengembalikan None jika seluruh percobaan gagal, sehingga
    pemanggil bisa melewati halaman ini tanpa menghentikan program.
    """
    sess = session or requests
    for attempt in range(1, MAX_RETRY + 1):
        try:
            resp = sess.get(url, headers=DEFAULT_HEADERS, timeout=REQUEST_TIMEOUT)
            if resp.status_code == 200:
                return resp.text
            if resp.status_code in (403, 429):
                log.warning(
                    "  [%s] status %s (diblokir/rate-limited), percobaan %d/%d",
                    url, resp.status_code, attempt, MAX_RETRY,
                )
            else:
                log.warning(
                    "  [%s] status %s, percobaan %d/%d",
                    url, resp.status_code, attempt, MAX_RETRY,
                )
        except requests.exceptions.RequestException as exc:
            log.warning(
                "  [%s] error koneksi: %s (percobaan %d/%d)",
                url, exc, attempt, MAX_RETRY,
            )
        time.sleep(REQUEST_DELAY * attempt)  # backoff bertahap
    log.error("  [%s] GAGAL setelah %d percobaan, dilewati.", url, MAX_RETRY)
    return None


def polite_sleep():
    time.sleep(REQUEST_DELAY)


def save_to_csv(records: list[dict], key: str) -> str:
    """
    Menyimpan list of dict ke file CSV di OUTPUT_DIR/<key>.csv.
    Header CSV diambil dari union semua field yang muncul, supaya
    aman walau tiap record punya struktur sedikit berbeda.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, f"{key}.csv")

    if not records:
        log.warning("  Tidak ada data untuk %s, file CSV tidak dibuat.", key)
        return path

    fieldnames = []
    for r in records:
        for k in r.keys():
            if k not in fieldnames:
                fieldnames.append(k)

    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)

    return path
