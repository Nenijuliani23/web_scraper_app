"""
Scraper untuk https://quotes.toscrape.com (versi statis/HTML biasa).
Struktur: setiap kutipan ada di <div class="quote"> berisi
<span class="text">, <small class="author">, dan beberapa
<a class="tag"> untuk tag-nya.
"""

import requests
from bs4 import BeautifulSoup

from config import MAX_RECORDS, MIN_RECORDS, WEBSITES
from scrapers.base_scraper import BaseScraper
from utils import fetch_html, polite_sleep

_CFG = next(w for w in WEBSITES if w["key"] == "quotes_toscrape")


class QuotesToScrapeScraper(BaseScraper):
    key = _CFG["key"]
    description = _CFG["description"]

    def scrape(self) -> list[dict]:
        records: list[dict] = []
        session = requests.Session()
        page = 1

        while len(records) < MAX_RECORDS:
            url = _CFG["url"].format(page=page)
            html = fetch_html(url, session)
            if html is None:
                break

            soup = BeautifulSoup(html, "lxml")
            quotes = soup.select("div.quote")
            if not quotes:
                break

            for q in quotes:
                try:
                    text = q.select_one("span.text").get_text(strip=True)
                    author = q.select_one("small.author").get_text(strip=True)
                    tags = [t.get_text(strip=True) for t in q.select("a.tag")]
                    records.append(
                        {
                            "quote": text,
                            "author": author,
                            "tags": "; ".join(tags),
                            "source_page": page,
                        }
                    )
                except AttributeError as exc:
                    self.log.warning("Melewati satu item rusak: %s", exc)
                    continue

                if len(records) >= MAX_RECORDS:
                    break

            # situs ini punya tombol "Next" -> berhenti kalau tidak ada
            if soup.select_one("li.next a") is None:
                break

            page += 1
            polite_sleep()

        if len(records) < MIN_RECORDS:
            self.log.warning("Hanya %d record diperoleh (< %d).", len(records), MIN_RECORDS)
        return records
