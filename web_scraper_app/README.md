# Aplikasi Web Scraping 10 Website (Python)

Aplikasi ini mengambil data dari 10 website berbeda, memprosesnya, dan
menyimpannya sebagai file CSV terpisah per website di folder `output/`,
lalu menampilkan ringkasan jumlah data yang berhasil diperoleh.

## ⚠️ Catatan penting
Kode ini **belum saya jalankan secara live** karena sandbox tempat saya
bekerja hanya boleh mengakses domain package manager (pypi, npm, github
API, dll), bukan situs sembarangan untuk scraping — percobaan `curl` ke
`books.toscrape.com` ditolak dengan `host_not_allowed`. Jalankan skrip
ini di komputer/server Anda sendiri yang punya akses internet penuh.

## 10 Website Target

| # | Key | Teknik | Deskripsi |
|---|---|---|---|
| 1 | books_toscrape | requests + BeautifulSoup | Katalog buku (judul, harga, rating, stok) |
| 2 | quotes_toscrape | requests + BeautifulSoup | Kutipan (quote, penulis, tag) |
| 3 | quotes_toscrape_js | Selenium (JS-rendered) | Versi kutipan yang di-render JavaScript |
| 4 | scrapethissite_countries | requests + BeautifulSoup | Data negara (ibu kota, populasi, luas) |
| 5 | scrapethissite_hockey | requests + BeautifulSoup | Statistik tim hockey NHL (tabel, paginasi) |
| 6 | scrapethissite_oscars | Selenium (AJAX) | Film pemenang Oscar per tahun |
| 7 | hackernews | requests + BeautifulSoup | Berita teratas Hacker News |
| 8 | wikipedia_gdp | requests + BeautifulSoup | Tabel PDB negara-negara dunia |
| 9 | github_trending | requests + BeautifulSoup | Repository trending harian GitHub |
| 10 | old_reddit_programming | requests + BeautifulSoup | Postingan teratas r/programming |

Setiap website sengaja dipilih berbeda strukturnya (kartu produk, tabel
HTML, AJAX, JS-render, paginasi berbeda-beda) supaya representatif
sebagai latihan menangani berbagai bentuk halaman.

## Instalasi
```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Selenium akan otomatis mengunduh ChromeDriver yang sesuai lewat
`webdriver-manager`, jadi Anda hanya perlu Google Chrome / Chromium
terpasang di sistem.

## Menjalankan
```bash
python main.py
```

Output:
- `output/<nama_website>.csv` — satu file per website
- Ringkasan tabel di terminal: jumlah record per website + status

## Struktur Proyek
```
web_scraper_app/
├── main.py                 # orchestrator, jalankan semua scraper + ringkasan
├── config.py                # daftar 10 website + parameter (limit, timeout, delay)
├── utils.py                  # logging, fetch dengan retry, penyimpanan CSV
├── requirements.txt
└── scrapers/
    ├── base_scraper.py       # kelas dasar: isolasi error per-website
    ├── toscrape_books.py
    ├── toscrape_quotes.py
    ├── toscrape_quotes_js.py
    ├── scrapethissite_countries.py
    ├── scrapethissite_hockey.py
    ├── scrapethissite_oscars.py
    ├── hackernews.py
    ├── wikipedia_gdp.py
    ├── github_trending.py
    └── old_reddit_programming.py
```

## Penanganan Kendala / Perubahan Struktur Halaman
- **Retry + backoff**: `utils.fetch_html` mencoba ulang hingga 3x
  dengan jeda bertahap bila request gagal/timeout/di-rate-limit.
- **Isolasi error per-website**: `BaseScraper.run()` membungkus
  `scrape()` dengan try/except sehingga kegagalan satu website tidak
  menghentikan proses scraping 9 website lainnya (dilihat di `main.py`
  yang juga membungkus tiap website dengan try/except tambahan).
- **Isolasi error per-item**: setiap parsing 1 record dibungkus
  try/except sendiri (elemen HTML hilang/berubah) supaya satu item
  rusak tidak menggagalkan seluruh halaman.
- **Selective selector**: parser memakai `soup.select_one(...)` yang
  mengembalikan `None` bila elemen tidak ditemukan, lalu diperiksa
  eksplisit — bukan asumsi elemen selalu ada.
- **Fallback tanpa index tetap**: scraper Wikipedia mencari tabel
  lewat class `wikitable` alih-alih index posisi, supaya lebih tahan
  bila urutan tabel di artikel berubah.
- **Delay antar-request** (`REQUEST_DELAY`) untuk sopan terhadap
  server dan mengurangi risiko diblokir.
- **Batas record** (`MIN_RECORDS`/`MAX_RECORDS` = 30–50): scraper
  berhenti begitu mencapai 50, dan mencatat warning bila hasil di
  bawah 30 (mis. situs sedang membatasi akses atau datanya memang
  lebih sedikit, seperti GitHub Trending yang cuma ~25 repo/hari).

## Menyesuaikan untuk Website Lain
Untuk mengganti salah satu target dengan website lain:
1. Tambahkan entri baru di `WEBSITES` (`config.py`).
2. Buat file baru di `scrapers/`, warisi `BaseScraper`, implementasikan
   `scrape() -> list[dict]` sesuai struktur HTML website tersebut
   (inspeksi lewat DevTools browser: klik kanan → Inspect).
3. Daftarkan nama class-nya di `CLASS_NAME_MAP` pada `main.py`.
