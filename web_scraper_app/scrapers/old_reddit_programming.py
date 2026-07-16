"""
Scraper untuk https://old.reddit.com/r/programming/
Menggunakan versi "old" reddit karena strukturnya statis (HTML biasa)
sehingga tidak butuh Selenium. Setiap post ada di <div class="thing">,
judul di <a class="title">, jumlah upvote di <div class="score unvoted">,
jumlah komentar di <a class="comments">. Navigasi halaman berikutnya
lewat link "next" di <span class="next-button">.
"""

from bs4 import BeautifulSoup

from config import MAX_RECORDS, MIN_RECORDS, WEBSITES
from scrapers.base_scraper import BaseScraper
from utils import fetch_html, polite_sleep

_CFG = next(w for w in WEBSITES if w["key"] == "old_reddit_programming")


class OldRedditProgrammingScraper(BaseScraper):
    key = _CFG["key"]
    description = _CFG["description"]

    def scrape(self) -> list[dict]:
        records: list[dict] = []
        url = _CFG["url"]

        while len(records) < MAX_RECORDS and url:
            html = fetch_html(url)
            if html is None:
                break

            soup = BeautifulSoup(html, "lxml")
            posts = soup.select("div.thing")
            if not posts:
                break

            for post in posts:
                if len(records) >= MAX_RECORDS:
                    break
                try:
                    title_tag = post.select_one("a.title")
                    title = title_tag.get_text(strip=True)
                    link = title_tag["href"]

                    score_tag = post.select_one("div.score.unvoted")
                    score = score_tag.get_text(strip=True) if score_tag else "N/A"

                    comments_tag = post.select_one("a.comments")
                    comments = comments_tag.get_text(strip=True) if comments_tag else "0 comments"

                    author_tag = post.select_one("a.author")
                    author = author_tag.get_text(strip=True) if author_tag else "[deleted]"

                    records.append(
                        {
                            "title": title,
                            "link": link,
                            "score": score,
                            "comments": comments,
                            "author": author,
                        }
                    )
                except (AttributeError, TypeError, KeyError) as exc:
                    self.log.warning("Melewati satu item rusak: %s", exc)
                    continue

            next_tag = soup.select_one("span.next-button a")
            url = next_tag["href"] if next_tag else None
            polite_sleep()

        if len(records) < MIN_RECORDS:
            self.log.warning("Hanya %d record diperoleh (< %d).", len(records), MIN_RECORDS)
        return records
