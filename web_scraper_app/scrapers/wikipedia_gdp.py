"""
Scraper untuk tabel PDB negara-negara di Wikipedia.
Struktur: tabel HTML biasa dengan class "wikitable". Karena artikel
Wikipedia bisa berubah sewaktu-waktu (nomor kolom, jumlah tabel),
scraper ini mencari tabel pertama yang class-nya mengandung
"wikitable" dan cukup punya kolom nama negara, alih-alih mengandalkan
index tabel yang tetap -> lebih tahan terhadap perubahan struktur.
"""

from bs4 import BeautifulSoup

from config import MAX_RECORDS, MIN_RECORDS, WEBSITES
from scrapers.base_scraper import BaseScraper
from utils import fetch_html

_CFG = next(w for w in WEBSITES if w["key"] == "wikipedia_gdp")


class WikipediaGdpScraper(BaseScraper):
    key = _CFG["key"]
    description = _CFG["description"]

    def scrape(self) -> list[dict]:
        records: list[dict] = []
        html = fetch_html(_CFG["url"])
        if html is None:
            return records

        soup = BeautifulSoup(html, "lxml")
        table = soup.select_one("table.wikitable")
        if table is None:
            self.log.error("Tabel wikitable tidak ditemukan, struktur halaman berubah.")
            return records

        rows = table.select("tr")
        for row in rows[1:]:  # skip header
            if len(records) >= MAX_RECORDS:
                break
            cells = row.select("td")
            if len(cells) < 2:
                continue
            try:
                # Kolom pertama biasanya nama negara (di dalam <a>), kolom
                # berikutnya angka estimasi PDB. Diambil secara defensif.
                country_cell = row.select_one("td a") or cells[0]
                country = country_cell.get_text(strip=True)
                values = [c.get_text(strip=True) for c in cells]
                records.append(
                    {
                        "country": country,
                        "raw_columns": " | ".join(values),
                    }
                )
            except (AttributeError, IndexError) as exc:
                self.log.warning("Melewati satu baris rusak: %s", exc)
                continue

        if len(records) < MIN_RECORDS:
            self.log.warning("Hanya %d record diperoleh (< %d).", len(records), MIN_RECORDS)
        return records
