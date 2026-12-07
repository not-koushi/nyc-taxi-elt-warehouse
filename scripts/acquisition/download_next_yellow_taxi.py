
import logging
import os
import re
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

import pyarrow.parquet as pq

TLC_DATA_PAGE = (
    "https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page"
)

DATA_DIR = Path("/opt/airflow/project/data/raw")
FILENAME_PATTERN = re.compile(
    r"yellow_tripdata_(\d{4})-(\d{2})\.parquet$"
)

CHUNK_SIZE = 1024 * 1024
TIMEOUT_SECONDS = 60


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


class TLCLinkParser(HTMLParser):
    """Collect links to official Yellow Taxi Parquet files."""

    def __init__(self):
        super().__init__()
        self.links = []
        self.current_href = None
        self.current_text = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "a":
            return

        attributes = dict(attrs)
        href = attributes.get("href")

        if href:
            self.current_href = href
            self.current_text = []

    def handle_data(self, data):
        if self.current_href is not None:
            self.current_text.append(data)

    def handle_endtag(self, tag):
        if tag.lower() != "a" or self.current_href is None:
            return

        label = " ".join(" ".join(self.current_text).split())

        self.links.append(
            {
                "href": self.current_href,
                "label": label,
            }
        )

        self.current_href = None
        self.current_text = []


def fetch_tlc_links():
    """Fetch official TLC page and extract Yellow Taxi links."""

    request = Request(
        TLC_DATA_PAGE,
        headers={
            "User-Agent": "NYC-Taxi-ELT-Warehouse/1.0",
        },
    )

    logger.info("Fetching official TLC dataset listing.")

    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        html = response.read().decode("utf-8", errors="replace")

    parser = TLCLinkParser()
    parser.feed(html)

    datasets = {}

    for link in parser.links:
        absolute_url = urljoin(TLC_DATA_PAGE, link["href"])
        filename = Path(urlparse(absolute_url).path).name

        match = FILENAME_PATTERN.fullmatch(filename)

        if not match:
            continue

        label = link["label"].lower()

        if "yellow taxi" not in label:
            continue

        year, month = match.groups()

        if not 1 <= int(month) <= 12:
            continue

        datasets[f"{year}-{month}"] = absolute_url

    logger.info(
        "Discovered %d official Yellow Taxi Parquet links.",
        len(datasets),
    )

    return datasets


def get_latest_local_month(data_dir):
    """Find the newest valid monthly filename already in data/raw."""

    months = []

    for path in data_dir.glob("yellow_tripdata_*.parquet"):
        match = FILENAME_PATTERN.fullmatch(path.name)

        if match:
            year, month = match.groups()

            if 1 <= int(month) <= 12:
                months.append(f"{year}-{month}")

    return max(months) if months else None


def next_month(month):
    """Return the month immediately following YYYY-MM."""

    year, month_number = map(int, month.split("-"))

    if month_number == 12:
        return f"{year + 1}-01"

    return f"{year}-{month_number + 1:02d}"


def download_file(url, destination):
    """Download to a temporary file and atomically promote it."""

    destination.parent.mkdir(parents=True, exist_ok=True)

    request = Request(
        url,
        headers={
            "User-Agent": "NYC-Taxi-ELT-Warehouse/1.0",
        },
    )

    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            suffix=".parquet.part",
            prefix="yellow_taxi_",
            dir=destination.parent,
            delete=False,
        ) as temporary_file:

            temporary_path = Path(temporary_file.name)

            with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
                while True:
                    chunk = response.read(CHUNK_SIZE)

                    if not chunk:
                        break

                    temporary_file.write(chunk)

        if temporary_path.stat().st_size == 0:
            raise ValueError("Downloaded file is empty.")

        logger.info("Validating downloaded Parquet file.")

        parquet_file = pq.ParquetFile(temporary_path)
        row_count = parquet_file.metadata.num_rows

        if row_count <= 0:
            raise ValueError("Downloaded Parquet file contains no rows.")

        logger.info("Downloaded file contains %d rows.", row_count)

        # Allow the host project user to read the downloaded dataset.
        os.chmod(temporary_path, 0o644)

        # Promote only after successful Parquet validation.
        os.replace(temporary_path, destination)

        logger.info("File saved successfully: %s", destination.name)

    finally:
        if temporary_path and temporary_path.exists():
            temporary_path.unlink()


def main():
    logger.info("Starting NYC TLC Yellow Taxi acquisition.")

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    datasets = fetch_tlc_links()

    if not datasets:
        raise RuntimeError(
            "No Yellow Taxi Parquet links were found on the official TLC page."
        )

    latest_local_month = get_latest_local_month(DATA_DIR)

    if latest_local_month is None:
        raise RuntimeError(
            "No existing monthly source file found. "
            "Set up the initial historical source file first."
        )

    target_month = next_month(latest_local_month)

    logger.info("Latest local month: %s", latest_local_month)
    logger.info("Next expected month: %s", target_month)

    download_url = datasets.get(target_month)

    if not download_url:
        logger.info(
            "Month %s is not listed by TLC yet. "
            "No download is necessary; the next scheduled run will check again.",
            target_month,
        )
        return

    filename = f"yellow_tripdata_{target_month}.parquet"
    destination = DATA_DIR / filename

    if destination.exists():
        logger.info(
            "%s already exists locally. No download required.",
            filename,
        )
        return

    logger.info("Downloading %s", filename)

    download_file(download_url, destination)

    logger.info("TLC acquisition completed successfully.")


if __name__ == "__main__":
    try:
        main()
    except (HTTPError, URLError, TimeoutError, OSError, ValueError):
        logger.exception("TLC acquisition failed.")
        raise

