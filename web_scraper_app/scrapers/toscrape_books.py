"""
Scraper untuk https://books.toscrape.com
Struktur: setiap buku ada di <article class="product_pod">, dengan
judul di <h3><a title="...">, harga di <p class="price_color">,
rating di class ke-2 pada <p class="star-rating XXX">, dan
ketersediaan di <p class="instock availability">.
Situs ini dipaginasi (page-1.html, page-2.html, ...).
"""

import requests
from bs4 import BeautifulSoup

from config import MAX_RECORDS, MIN_RECORDS, WEBSITES
from scrapers.base_scraper import BaseScraper
from utils import fetch_html, polite_sleep

_CFG = next(w for w in WEBSITES if w["key"] == "books_toscrape")

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


class BooksToScrapeScraper(BaseScraper):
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
                break  # halaman gagal diambil / sudah habis

            soup = BeautifulSoup(html, "lxml")
            books = soup.select("article.product_pod")
            if not books:
                break  # tidak ada buku lagi -> akhir katalog

            for b in books:
                try:
                    title = b.select_one("h3 a")["title"].strip()
                    price = b.select_one("p.price_color").get_text(strip=True)
                    rating_class = b.select_one("p.star-rating")["class"][1]
                    rating = RATING_MAP.get(rating_class, None)
                    availability = b.select_one(
                        "p.instock.availability"
                    ).get_text(strip=True)
                    records.append(
                        {
                            "title": title,
                            "price": price,
                            "rating_stars": rating,
                            "availability": availability,
                            "source_page": page,
                        }
                    )
                except (TypeError, AttributeError, KeyError) as exc:
                    self.log.warning("Melewati satu item rusak: %s", exc)
                    continue

                if len(records) >= MAX_RECORDS:
                    break

            page += 1
            polite_sleep()

        if len(records) < MIN_RECORDS:
            self.log.warning(
                "Hanya %d record diperoleh (< %d), situs mungkin membatasi akses.",
                len(records), MIN_RECORDS,
            )
        return records
