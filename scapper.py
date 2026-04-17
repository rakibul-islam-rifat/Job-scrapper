from bs4 import BeautifulSoup, Tag


def get_title(card: Tag) -> str | None:
    tag: Tag | None = card.select_one("div.media-content > h2.title.is-5")
    return tag.get_text(strip=True) if tag else None


def get_company(card: Tag) -> str | None:
    tag: Tag | None = card.select_one("div.media-content > h3.subtitle.is-6.company")
    return tag.get_text(strip=True) if tag else None


def get_location(card: Tag) -> str | None:
    tag: Tag | None = card.select_one("div.content > p.location")
    return tag.get_text(strip=True) if tag else None


def get_link(card: Tag) -> str | None:
    tag: Tag | None = card.select_one(
        "footer.card-footer > a.card-footer-item: last-child"
    )
    return str(tag.get("href")) if tag else None


def scrape_jobs(source_code: str):
    soup = BeautifulSoup(source_code, "lxml")
    return [
        {
            "Title": get_title(card),
            "Company": get_company(card),
            "Location": get_location(card),
            "URL": get_link(card),
        }
        for card in soup.select("div.column.is-half")
    ]
