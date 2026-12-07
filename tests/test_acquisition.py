
from scripts.acquisition.download_next_yellow_taxi import (
    TLCLinkParser,
    next_month,
)


def test_next_month_normal():
    assert next_month("2025-01") == "2025-02"


def test_next_month_december():
    assert next_month("2025-12") == "2026-01"


def test_next_month_leading_zero():
    assert next_month("2025-09") == "2025-10"


def test_tlc_link_parser():
    html = """
    <html>
      <a href="https://example.com/yellow_tripdata_2025-02.parquet">
        Yellow Taxi Trip Records
      </a>
      <a href="https://example.com/green_tripdata_2025-02.parquet">
        Green Taxi Trip Records
      </a>
    </html>
    """

    parser = TLCLinkParser()
    parser.feed(html)

    assert len(parser.links) == 2
    assert "Yellow Taxi Trip Records" in parser.links[0]["label"]

