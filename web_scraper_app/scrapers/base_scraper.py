"""
base_scraper.py
Kelas dasar (abstract) untuk semua scraper. Setiap scraper spesifik
per-website mewarisi kelas ini dan hanya perlu mengimplementasikan
method `scrape()` yang mengembalikan list of dict (record).

Kelas ini menstandarkan:
- pencatatan jumlah record yang berhasil/gagal diambil
- pembatasan jumlah record (MIN/MAX_RECORDS)
- penanganan exception per-halaman agar satu error tidak menghentikan
  seluruh proses scraping website lain
"""

from abc import ABC, abstractmethod

from config import MAX_RECORDS
from utils import get_logger


class BaseScraper(ABC):
    key: str = "base"
    description: str = ""

    def __init__(self):
        self.log = get_logger(self.key)

    @abstractmethod
    def scrape(self) -> list[dict]:
        """Harus dioverride. Mengembalikan list of dict hasil scraping."""
        raise NotImplementedError

    def run(self) -> list[dict]:
        """
        Wrapper yang dipanggil oleh main.py. Menangkap semua exception
        supaya kegagalan pada satu website tidak menghentikan scraping
        website lain, lalu memotong hasil ke MAX_RECORDS.
        """
        self.log.info("Mulai scraping: %s (%s)", self.key, self.description)
        try:
            records = self.scrape()
        except Exception as exc:  # noqa: BLE001 - sengaja luas, ini titik isolasi error
            self.log.error("Scraping %s gagal total: %s", self.key, exc)
            return []

        if len(records) > MAX_RECORDS:
            records = records[:MAX_RECORDS]

        self.log.info("Selesai: %s -> %d record", self.key, len(records))
        return records
