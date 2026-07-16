"""
Scraper untuk https://news.ycombinator.com
Struktur: setiap berita ada di <tr class="athing"> (judul + link),
diikuti <tr> berikutnya berisi <span class="score"> dan jumlah
komentar. Dipaginasi lewat ?p=.
"""

from bs4 import BeautifulSoup

from config import MAX_RECORDS, MIN_RECORDS, WEBSITES
from scrapers.base_scraper import BaseScraper
from utils import fetch_html, polite_sleep

_CFG = next(w for w in WEBSITES if w["key"] == "hackernews")


class HackerNewsScraper(BaseScraper):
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
            titles = soup.select("tr.athing")
            if not titles:
                break

            for row in titles:
                if len(records) >= MAX_RECORDS:
                    break
                try:
                    title_tag = row.select_one("span.titleline a")
                    title = title_tag.get_text(strip=True)
                    link = title_tag["href"]

                    subtext = row.find_next_sibling("tr").select_one("td.subtext")
                    score_tag = subtext.select_one("span.score") if subtext else None
                    score = score_tag.get_text(strip=True) if score_tag else "0 points"

                    comments_tag = subtext.select("a")[-1] if subtext else None
                    comments = comments_tag.get_text(strip=True) if comments_tag else "0 comments"

                    records.append(
                        {
                            "title": title,
                            "link": link,
                            "score": score,
                            "comments": comments,
                            "source_page": page,
                        }
                    )
                except (AttributeError, TypeError, IndexError) as exc:
                    self.log.warning("Melewati satu item rusak: %s", exc)
                    continue

            page += 1
            polite_sleep()

        if len(records) < MIN_RECORDS:
            self.log.warning("Hanya %d record diperoleh (< %d).", len(records), MIN_RECORDS)
        return records
