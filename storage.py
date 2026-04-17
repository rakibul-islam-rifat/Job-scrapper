import csv
import logging
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

logger: logging.Logger = logging.getLogger(__name__)
root_folder: Path = Path(__file__).parent
field_names: list[str] = ["Title", "Company", "Location", "URL"]


def normalize_url(url: str) -> str:
    parts = urlsplit(url)
    return urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))


def load_seen_urls(filepath: Path) -> set[str]:
    with open(filepath, encoding="utf-8") as rf:
        reader = csv.DictReader(rf)
        return {normalize_url(url) for job in reader if (url := job.get("URL"))}


def save_jobs(filename: str, jobs: list[dict]) -> int:
    csv_file: Path = root_folder / f"{filename}.csv"
    job_count = 0

    if file_exists := csv_file.is_file():
        seen_urls: set[str] = load_seen_urls(csv_file)
        logger.info("Loaded %d seen URLs from %s", len(seen_urls), csv_file.name)
    else:
        seen_urls = set()
        logger.info("No existing file found, creating new: %s", csv_file.name)

    with open(csv_file, "a", encoding="utf-8", newline="") as wf:
        writer = csv.DictWriter(
            wf, fieldnames=field_names, restval="N/A", extrasaction="ignore"
        )

        if not file_exists:
            writer.writeheader()

        for job in jobs:
            url: str | None = (
                normalize_url(raw_url) if (raw_url := job.get("URL")) else None
            )

            if url:
                if url in seen_urls:
                    continue
                seen_urls.add(url)

            writer.writerow(job)
            job_count += 1

    logger.info("Saved %d new jobs to %s", job_count, csv_file.name)
    return job_count
