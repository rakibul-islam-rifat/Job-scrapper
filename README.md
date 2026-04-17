# 🔍 Job Listing Scraper

A Python automation tool that monitors job listings, filters by keywords, detects new postings since the last run, sends email alerts, and runs automatically every 6 hours.

---

## Features

- Scrapes job title, company, location, and application URL
- Filters listings by one or more keywords (e.g. `python django`)
- Detects and saves only **new** listings since the last run
- Sends email alerts when new jobs are found
- Runs on a schedule automatically every 6 hours
- Retry logic with exponential backoff for network failures
- Rate limiting between requests
- Structured logging to both console and rotating log file

---

## Project Structure

```
job-listing-scraper/
├── main.py          # Entry point — scheduler and orchestration
├── fetch_urls.py    # HTTP requests with retry and rate limiting
├── scrapper.py      # BeautifulSoup HTML parsing
├── storage.py       # CSV storage and duplicate detection
├── notifier.py      # Email alerts via smtplib
├── logger_setup.py  # Logging configuration
├── .env             # Credentials (never committed)
├── .env.example     # Template for credentials
├── .gitignore
└── README.md
```

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/your-username/job-listing-scraper.git
cd job-listing-scraper
```

### 2. Install dependencies

This project uses [uv](https://github.com/astral-sh/uv) for package management.

```bash
uv sync
```

Or with pip:

```bash
pip install -r requirements.txt
```

### 3. Configure credentials

Copy the example env file and fill in your details:

```bash
cp .env.example .env
```

Open `.env` and add your Gmail credentials:

```
EMAIL=your_email@gmail.com
APP_PASSWORD=your_16_character_app_password
```

> **Important:** Use a Gmail App Password, not your real Gmail password. See [how to generate one](https://support.google.com/accounts/answer/185833).

### 4. Run

```bash
python main.py
```

You will be prompted for:

- **Output filename** — name of the CSV file to save results (e.g. `python_jobs` — saves as `python_jobs.csv`)
- **Keywords** — space-separated filter terms (e.g. `python django`) — leave blank to save all listings

The scraper runs immediately on start, then every 6 hours. Press `Ctrl+C` to stop.

---

## How Duplicate Detection Works

On every run, the scraper loads all URLs already saved in the CSV and only writes listings it hasn't seen before. This means:

- First run → all matching jobs are saved
- Subsequent runs → only genuinely new listings are saved and alerted

> **Note:** Use a separate output file for each keyword set. Mixing keywords in the same file may cause unexpected duplicate detection behaviour. For example, use `python_jobs.csv` for `python django` and `developer_jobs.csv` for `developer`.

---

## Dependencies

| Package | Purpose |
|---|---|
| `requests` | HTTP requests |
| `beautifulsoup4` | HTML parsing |
| `lxml` | HTML parser backend |
| `apscheduler` | Job scheduling |
| `python-dotenv` | Credentials from `.env` |

---

## Example Output

**CSV (`python_jobs.csv`):**

```
Title,Company,Location,URL
Senior Python Developer,Example Corp,Remote,https://example.com/jobs/1
Python Backend Engineer,Startup Ltd,New York,https://example.com/jobs/2
```

**Email alert:**

> **New jobs found**
>
> 3 new jobs found.
> They have been added to your specified file filtered by your category.

---

## Notes

- This project scrapes [Real Python Fake Jobs](https://realpython.github.io/fake-jobs/) — a sandbox site built for web scraping practice.
- Email alerts require a Gmail account with 2-Step Verification enabled.
- The scheduler runs every 6 hours. To change the interval, modify `hours=6` in `main.py`.