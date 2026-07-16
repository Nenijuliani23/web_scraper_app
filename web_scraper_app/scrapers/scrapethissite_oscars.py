"""
Scraper untuk https://www.scrapethissite.com/pages/ajax-javascript/
Struktur: daftar film pemenang Oscar dimuat via AJAX setelah user
klik tombol tahun (2010-2015). Karena kontennya dimuat secara
dinamis, digunakan Selenium untuk mengklik setiap tombol tahun lalu
membaca tabel hasil <table class="table"> yang muncul.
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

_CFG = next(w for w in WEBSITES if w["key"] == "scrapethissite_oscars")
YEARS = [2010, 2011, 2012, 2013, 2014, 2015]
BASE_URL = "https://www.scrapethissite.com/pages/ajax-javascript/"


def _build_driver():
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--window-size=1280,1024")
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=opts)


class ScrapeThisSiteOscarsScraper(BaseScraper):
    key = _CFG["key"]
    description = _CFG["description"]

    def scrape(self) -> list[dict]:
        records: list[dict] = []
        driver = None
        try:
            driver = _build_driver()
            driver.get(BASE_URL)

            for year in YEARS:
                if len(records) >= MAX_RECORDS:
                    break
                try:
                    btn = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.ID, str(year)))
                    )
                    btn.click()
                    WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.CLASS_NAME, "film-title"))
                    )
                except Exception as exc:
                    self.log.warning("Gagal memuat data tahun %s: %s", year, exc)
                    continue

                soup = BeautifulSoup(driver.page_source, "lxml")
                rows = soup.select("table.table tr")
                for row in rows:
                    if len(records) >= MAX_RECORDS:
                        break
                    title = row.select_one("td.film-title")
                    nominations = row.select_one("td.film-nominations")
                    best_picture = row.select_one("td.film-best-picture")
                    if title is None:
                        continue
                    records.append(
                        {
                            "year": year,
                            "film_title": title.get_text(strip=True),
                            "nominations": nominations.get_text(strip=True) if nominations else None,
                            "won_best_picture": bool(best_picture and best_picture.get_text(strip=True)),
                        }
                    )
        except Exception as exc:
            self.log.error("Selenium error: %s", exc)
        finally:
            if driver is not None:
                driver.quit()

        if len(records) < MIN_RECORDS:
            self.log.warning("Hanya %d record diperoleh (< %d).", len(records), MIN_RECORDS)
        return records
