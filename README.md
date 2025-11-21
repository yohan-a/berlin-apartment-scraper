# Berlin Apartment Scraper & API

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Flask](https://img.shields.io/badge/Flask-API-green)
![MySQL](https://img.shields.io/badge/MySQL-Docker-orange)
![Status](https://img.shields.io/badge/Status-Active-success)

A small ETL pipeline that scrapes apartment listings from WG‑Gesucht, stores them in a MySQL database, and exposes the data via a Flask JSON API.

## Architecture

- Scraper: Python script using `requests` + `beautifulsoup4` to extract listings.
- Persistence: MySQL (containerized) with a UNIQUE constraint on `url` to deduplicate.
- API: Flask app that returns stored apartments as JSON.

## Tech stack

- Python 3.10+
- Flask
- requests, beautifulsoup4
- MySQL (Docker)
- python-dotenv

---

## Quick start

Prerequisites

- Docker Desktop (for MySQL)
- Python 3 (for running scraper and API)

1) Clone and set up a virtualenv

Windows (cmd.exe):

```cmd
git clone https://github.com/YOUR_USERNAME/berlin-apartment-scraper.git
cd berlin-apartment-scraper
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
```

PowerShell (alternative activation):

```powershell
.\venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2) Start MySQL in Docker

This project expects a MySQL database. The example below maps container port 3306 → host 3307 to avoid conflicts.

```bash
docker run --name berlin-db-mysql \
  -e MYSQL_ROOT_PASSWORD=mysecretpassword \
  -e MYSQL_DATABASE=apartments \
  -p 3307:3306 \
  -d mysql:latest
```

3) Initialize schema

Windows (cmd.exe):

```cmd
type schema.sql | docker exec -i berlin-db-mysql mysql -u root -pmysecretpassword apartments
```

PowerShell:

```powershell
Get-Content schema.sql | docker exec -i berlin-db-mysql mysql -u root -pmysecretpassword apartments
```

macOS / Linux:

```bash
cat schema.sql | docker exec -i berlin-db-mysql mysql -u root -pmysecretpassword apartments
```

4) Configure environment

Create a `.env` file in the project root with a `DATABASE_URL` in this format:

```env
DATABASE_URL="mysql://root:mysecretpassword@localhost:3307/apartments"
```

The project uses `python-dotenv` to load this value.

---

## Usage

Populate the database by running the scraper:

```bash
python scraper.py
```

Start the API (development server):

```bash
python app.py
```

Visit the endpoint:

http://127.0.0.1:5000/apartments

You will receive JSON with fields like `title`, `price`, `size`, `address`, `url`, and `scraped_at`.

## Notes & best practices

- `db.py` requires `DATABASE_URL`. If it is missing the module will raise an error during import.
- The scraper's HTML selectors are fragile — if WG‑Gesucht changes layout the scraper may stop finding listings.
- Be respectful of the target website's robots.txt and terms of service. Add rate limiting and retries for robustness.

## Future improvements

- Add scheduling (cron / GitHub Actions) to run the scraper periodically.
- Add tests for the HTML parsing and DB layer.
- Provide an SQLite fallback for local development if you don't want to run MySQL.

## Author

Yohan Amaratunga — CS Student, Berlin
