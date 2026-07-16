"""
Scraper untuk https://www.scrapethissite.com/pages/simple/
Struktur: setiap negara ada di <div class="country">, dengan nama di
<h3 class="country-name">, dan detail (capital/population/area) di
<span class="country-capital">, <span class="country-population">,
<span class="country-area">. Halaman ini statis, tidak dipaginasi.
"""

from bs4 import BeautifulSoup

from config import MAX_RECORDS, MIN_RECORDS, WEBSITES
from scrapers.base_scraper import BaseScraper
from utils import fetch_html

_CFG = next(w for w in WEBSITES if w["key"] == "scrapethissite_countries")


class ScrapeThisSiteCountriesScraper(BaseScraper):
    key = _CFG["key"]
    description = _CFG["description"]

    def scrape(self) -> list[dict]:
        records: list[dict] = []
        html = fetch_html(_CFG["url"])
        if html is None:
            return records

        soup = BeautifulSoup(html, "lxml")
        countries = soup.select("div.country")

        for c in countries:
            if len(records) >= MAX_RECORDS:
                break
            try:
                name = c.select_one("h3.country-name").get_text(strip=True)
                capital = c.select_one("span.country-capital").get_text(strip=True)
                population = c.select_one("span.country-population").get_text(strip=True)
                area = c.select_one("span.country-area").get_text(strip=True)
                records.append(
                    {
                        "country": name,
                        "capital": capital,
                        "population": population,
                        "area_km2": area,
                    }
                )
            except AttributeError as exc:
                self.log.warning("Melewati satu item rusak: %s", exc)
                continue

        if len(records) < MIN_RECORDS:
            self.log.warning("Hanya %d record diperoleh (< %d).", len(records), MIN_RECORDS)
        return records
