"""
main.py
Titik masuk aplikasi. Menjalankan scraper untuk 10 website yang
didefinisikan di config.py, menyimpan hasil masing-masing ke file
CSV terpisah (output/<nama_website>.csv), lalu menampilkan ringkasan
jumlah data yang berhasil diperoleh per website.

Cara pakai:
    pip install -r requirements.txt
    python main.py
"""

import importlib
import time

from config import WEBSITES
from utils import get_logger, save_to_csv

log = get_logger("main")

# Mapping key module -> nama class scraper di dalamnya
CLASS_NAME_MAP = {
    "toscrape_books": "BooksToScrapeScraper",
    "toscrape_quotes": "QuotesToScrapeScraper",
    "toscrape_quotes_js": "QuotesJsScraper",
    "scrapethissite_countries": "ScrapeThisSiteCountriesScraper",
    "scrapethissite_hockey": "ScrapeThisSiteHockeyScraper",
    "scrapethissite_oscars": "ScrapeThisSiteOscarsScraper",
    "hackernews": "HackerNewsScraper",
    "wikipedia_gdp": "WikipediaGdpScraper",
    "github_trending": "GithubTrendingScraper",
    "old_reddit_programming": "OldRedditProgrammingScraper",
}


def load_scraper(module_name: str):
    """Import dinamis modul scraper dan instansiasi class-nya."""
    module = importlib.import_module(f"scrapers.{module_name}")
    class_name = CLASS_NAME_MAP[module_name]
    scraper_class = getattr(module, class_name)
    return scraper_class()


def main():
    start = time.time()
    summary = []  # list of (key, description, jumlah_record, path_csv, status)

    log.info("=" * 70)
    log.info("MULAI PROSES SCRAPING %d WEBSITE", len(WEBSITES))
    log.info("=" * 70)

    for site_cfg in WEBSITES:
        key = site_cfg["key"]
        try:
            scraper = load_scraper(site_cfg["module"])
            records = scraper.run()
            path = save_to_csv(records, key)
            status = "OK" if records else "GAGAL / KOSONG"
            summary.append((key, site_cfg["description"], len(records), path, status))
        except Exception as exc:  # isolasi total per-website
            log.error("Website '%s' gagal diproses total: %s", key, exc)
            summary.append((key, site_cfg["description"], 0, "-", f"ERROR: {exc}"))

    elapsed = time.time() - start

    # ---- Ringkasan akhir ----
    print("\n" + "=" * 78)
    print("RINGKASAN HASIL SCRAPING")
    print("=" * 78)
    print(f"{'Website':<26}{'Deskripsi':<32}{'Jumlah':<8}{'Status':<12}")
    print("-" * 78)
    total_records = 0
    total_ok = 0
    for key, desc, count, _path, status in summary:
        desc_short = (desc[:29] + "...") if len(desc) > 29 else desc
        print(f"{key:<26}{desc_short:<32}{count:<8}{status:<12}")
        total_records += count
        if status == "OK":
            total_ok += 1
    print("-" * 78)
    print(f"Total website berhasil : {total_ok} / {len(WEBSITES)}")
    print(f"Total record terkumpul : {total_records}")
    print(f"Waktu proses           : {elapsed:.1f} detik")
    print(f"File CSV tersimpan di  : ./output/")
    print("=" * 78)


if __name__ == "__main__":
    main()
