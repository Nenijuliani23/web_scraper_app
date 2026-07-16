"""
Scraper untuk https://www.scrapethissite.com/pages/forms/
Struktur: tabel <table class="table"> berisi baris <tr class="team">
dengan kolom-kolom seperti nama tim, tahun, wins, losses, gf, ga, dsb.
Halaman ini dipaginasi lewat parameter ?page_num=.
"""

from bs4 import BeautifulSoup

from config import MAX_RECORDS, MIN_RECORDS, WEBSITES
from scrapers.base_scraper import BaseScraper
from utils import fetch_html, polite_sleep

_CFG = next(w for w in WEBSITES if w["key"] == "scrapethissite_hockey")

COLUMN_MAP = {
    "name": "team_name",
    "year": "year",
    "wins": "wins",
    "losses": "losses",
    "ot-losses": "ot_losses",
    "pct": "win_pct",
    "gf": "goals_for",
    "ga": "goals_against",
    "diff": "goal_diff",
}


class ScrapeThisSiteHockeyScraper(BaseScraper):
    key = _CFG["key"]
    description = _CFG["description"]

    def scrape(self) -> list[dict]:
        records: list[dict] = []
        page = 1

        while len(records) < MAX_RECORDS:
            url = _CFG["url"].format(page=page)
            html = fetch_html(url)
            if html is None:
                break

            soup = BeautifulSoup(html, "lxml")
            rows = soup.select("tr.team")
            if not rows:
                break

            for row in rows:
                if len(records) >= MAX_RECORDS:
                    break
                record = {}
                for css_class, field_name in COLUMN_MAP.items():
                    cell = row.select_one(f"td.{css_class}")
                    record[field_name] = cell.get_text(strip=True) if cell else None
                records.append(record)

            page += 1
            polite_sleep()

        if len(records) < MIN_RECORDS:
            self.log.warning("Hanya %d record diperoleh (< %d).", len(records), MIN_RECORDS)
        return records
