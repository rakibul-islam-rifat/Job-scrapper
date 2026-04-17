import logging
from datetime import datetime

from apscheduler.schedulers.blocking import BlockingScheduler

from fetch_urls import fetch_url, requests
from logger_setup import setup_logging
from notifier import send_alert
from scapper import scrape_jobs
from storage import save_jobs

setup_logging("job_report.log")
logger: logging.Logger = logging.getLogger(__name__)


def check_jobs(url: str, filename: str, keywords: list[str]) -> None:
    response: requests.Response = fetch_url(url)
    source_code = response.text

    jobs: list[dict] = scrape_jobs(source_code)

    if keywords:
        jobs = [
            job
            for job in jobs
            if any(keyword in job["Title"].lower() for keyword in keywords)
        ]

    logger.info("Filtered to %d jobs matching '%s'", len(jobs), keywords)

    job_count: int = save_jobs(filename, jobs)

    if job_count == 0:
        logger.info("No new jobs found since last run.")
    else:
        logger.info("Script ran successfully! %d new jobs added.", job_count)
        try:
            subject = "New jobs found"
            plain_body: str = f"{job_count} new jobs found.\nThey have been added to your specified file filtered by your category."
            html_body: str = f"<p><b>{job_count}</b> new jobs found</p><p>They have been added to your specified file filtered by your category.</p>"
            send_alert(sub=subject, plain=plain_body, html_text=html_body)

        except RuntimeError as e:
            logger.warning("Failed to send Email, cause: %s", e)


def main() -> None:
    url: str = "https://realpython.github.io/fake-jobs/"

    filename: str = input("Please input the name of the file you wanna save as:- ")
    if not filename.strip():
        logger.error("Invalid Filename")
        return

    keywords: list[str] = (
        input("Filter by keywords (space-separated, leave blank for all):- ")
        .lower()
        .strip()
        .split()
    )

    scheduler = BlockingScheduler()

    scheduler.add_job(
        func=check_jobs,
        trigger="interval",
        hours=6,
        args=[url, filename, keywords],
        next_run_time=datetime.now(),
    )

    try:
        scheduler.start()
    except KeyboardInterrupt:
        logger.warning("\n\nScheduler stopped. Was checking every 6 hours.\n\n")


if __name__ == "__main__":
    main()
