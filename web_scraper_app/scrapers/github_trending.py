"""
Scraper untuk https://github.com/trending
Struktur: setiap repo ada di <article class="Box-row">, dengan nama
repo di <h2 class="h3 lh-condensed"><a href="/owner/repo">, deskripsi
di <p class="col-9...">, bahasa pemrograman di
<span itemprop="programmingLanguage">, dan jumlah star di
<a href="/owner/repo/stargazers">. Halaman ini tidak dipaginasi
(hanya menampilkan ~25 repo/hari), sehingga jika total < MIN_RECORDS
itu wajar dan dicatat sebagai catatan, bukan kegagalan.
"""

from bs4 import BeautifulSoup

from config import MAX_RECORDS, WEBSITES
from scrapers.base_scraper import BaseScraper
from utils import fetch_html

_CFG = next(w for w in WEBSITES if w["key"] == "github_trending")


class GithubTrendingScraper(BaseScraper):
    key = _CFG["key"]
    description = _CFG["description"]

    def scrape(self) -> list[dict]:
        records: list[dict] = []
        html = fetch_html(_CFG["url"])
        if html is None:
            return records

        soup = BeautifulSoup(html, "lxml")
        repos = soup.select("article.Box-row")

        for repo in repos:
            if len(records) >= MAX_RECORDS:
                break
            try:
                name_tag = repo.select_one("h2 a")
                full_name = name_tag.get_text(strip=True).replace("\n", "").replace(" ", "")
                url = "https://github.com" + name_tag["href"]

                desc_tag = repo.select_one("p")
                description = desc_tag.get_text(strip=True) if desc_tag else ""

                lang_tag = repo.select_one('span[itemprop="programmingLanguage"]')
                language = lang_tag.get_text(strip=True) if lang_tag else "N/A"

                star_tag = repo.select_one('a[href$="/stargazers"]')
                stars = star_tag.get_text(strip=True) if star_tag else "0"

                records.append(
                    {
                        "repository": full_name,
                        "url": url,
                        "description": description,
                        "language": language,
                        "total_stars": stars,
                    }
                )
            except (AttributeError, TypeError, KeyError) as exc:
                self.log.warning("Melewati satu item rusak: %s", exc)
                continue

        self.log.info(
            "GitHub Trending hanya menampilkan ~25 repo/hari; "
            "%d record diperoleh dari halaman ini.", len(records),
        )
        return records
