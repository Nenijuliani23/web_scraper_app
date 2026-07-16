"""
Scraper untuk https://quotes.toscrape.com/js/ - versi JS-rendered.
Konten di-generate oleh JavaScript sehingga requests+BeautifulSoup
saja tidak cukup; di sini dipakai Selenium (headless Chrome) untuk
merender halaman terlebih dahulu sebelum di-parse.
"""

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

from config import MAX_RECORDS, MIN_RECORDS, WEBSITES
from scrapers.base_scraper import BaseScraper

_CFG = next(w for w in WEBSITES if w["key"] == "quotes_toscrape_js")


def _build_driver():
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--window-size=1280,1024")
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=opts)


class QuotesJsScraper(BaseScraper):
    key = _CFG["key"]
    description = _CFG["description"]

    def scrape(self) -> list[dict]:
        records: list[dict] = []
        driver = None
        try:
            driver = _build_driver()
            page = 1
            while len(records) < MAX_RECORDS:
                url = _CFG["url"].format(page=page)
                driver.get(url)
                try:
                    WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.CLASS_NAME, "quote"))
                    )
                except Exception:
                    break  # halaman kosong / sudah habis

                soup = BeautifulSoup(driver.page_source, "lxml")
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

                if soup.select_one("li.next a") is None:
                    break
                page += 1
        except Exception as exc:
            self.log.error("Selenium error: %s", exc)
        finally:
            if driver is not None:
                driver.quit()

        if len(records) < MIN_RECORDS:
            self.log.warning("Hanya %d record diperoleh (< %d).", len(records), MIN_RECORDS)
        return records
