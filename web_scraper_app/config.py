"""
config.py
Konfigurasi terpusat: daftar 10 website target, strategi scraping-nya,
serta parameter umum (limit record, timeout, delay, user-agent).
"""

MIN_RECORDS = 30
MAX_RECORDS = 50
REQUEST_TIMEOUT = 15          # detik
REQUEST_DELAY = 1.0           # jeda antar request (detik) -> sopan terhadap server
MAX_RETRY = 3
OUTPUT_DIR = "output"

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
}

# Setiap entri mendefinisikan:
#   key       -> nama unik, dipakai sebagai nama file CSV
#   url       -> alamat yang di-scrape
#   method    -> "requests" (statis) atau "selenium" (butuh render JS)
#   module    -> nama modul scraper di folder scrapers/
WEBSITES = [
    {
        "key": "books_toscrape",
        "url": "https://books.toscrape.com/catalogue/page-{page}.html",
        "method": "requests",
        "module": "toscrape_books",
        "description": "Katalog buku (judul, harga, rating, stok)",
    },
    {
        "key": "quotes_toscrape",
        "url": "https://quotes.toscrape.com/page/{page}/",
        "method": "requests",
        "module": "toscrape_quotes",
        "description": "Kutipan (quote, penulis, tag)",
    },
    {
        "key": "quotes_toscrape_js",
        "url": "https://quotes.toscrape.com/js/page/{page}/",
        "method": "selenium",
        "module": "toscrape_quotes_js",
        "description": "Kutipan versi JS-rendered (butuh Selenium)",
    },
    {
        "key": "scrapethissite_countries",
        "url": "https://www.scrapethissite.com/pages/simple/",
        "method": "requests",
        "module": "scrapethissite_countries",
        "description": "Data negara (nama, ibu kota, populasi, luas area)",
    },
    {
        "key": "scrapethissite_hockey",
        "url": "https://www.scrapethissite.com/pages/forms/?page_num={page}",
        "method": "requests",
        "module": "scrapethissite_hockey",
        "description": "Statistik tim hockey NHL per musim",
    },
    {
        "key": "scrapethissite_oscars",
        "url": "https://www.scrapethissite.com/pages/ajax-javascript/#{year}",
        "method": "selenium",
        "module": "scrapethissite_oscars",
        "description": "Film pemenang Oscar per tahun (AJAX, butuh Selenium)",
    },
    {
        "key": "hackernews",
        "url": "https://news.ycombinator.com/news?p={page}",
        "method": "requests",
        "module": "hackernews",
        "description": "Daftar berita teratas Hacker News",
    },
    {
        "key": "wikipedia_gdp",
        "url": "https://en.wikipedia.org/wiki/List_of_countries_by_GDP_(nominal)",
        "method": "requests",
        "module": "wikipedia_gdp",
        "description": "Tabel PDB negara-negara dunia (IMF estimate)",
    },
    {
        "key": "github_trending",
        "url": "https://github.com/trending?since=daily",
        "method": "requests",
        "module": "github_trending",
        "description": "Repository trending harian di GitHub",
    },
    {
        "key": "old_reddit_programming",
        "url": "https://old.reddit.com/r/programming/",
        "method": "requests",
        "module": "old_reddit_programming",
        "description": "Postingan teratas subreddit r/programming",
    },
]
