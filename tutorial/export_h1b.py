#!/usr/bin/env python3
"""
Export H1B Sponsors FY2025 database from Notion to CSV.

Uses the Python Notion API wrapper (notion_client.py) for a complete export
with automatic pagination -- no 25-result search cap.

Prerequisites:
  1. Set NOTION_TOKEN env var (internal integration token)
  2. Share the "H1B Sponsors -- FY2025" database with your integration
  3. Install: pip install (nothing extra -- uses stdlib only)

Usage:
  export NOTION_TOKEN="ntn_..."
  python export_h1b.py                      # auto-finds DB, exports CSV
  python export_h1b.py --db-id <UUID>       # use known DB ID
  python export_h1b.py -o sponsors.csv      # custom output path
"""

import sys
import os
import csv
import argparse

# Add parent directory so we can import the wrapper
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "notion_wrapper"))

from notion_client import NotionClient


# ---------------------------------------------------------------------------
# Property extraction helpers
# ---------------------------------------------------------------------------

def extract_title(prop: dict) -> str:
    """Extract plain text from a Notion title property."""
    title_arr = prop.get("title", [])
    return "".join(t.get("plain_text", "") for t in title_arr)


def extract_number(prop: dict):
    """Extract a number value (returns None if empty)."""
    return prop.get("number")


def extract_select(prop: dict) -> str:
    """Extract the name from a select property."""
    sel = prop.get("select")
    return sel.get("name", "") if sel else ""


def extract_rich_text(prop: dict) -> str:
    """Extract plain text from a rich_text property."""
    texts = prop.get("rich_text", [])
    return "".join(t.get("plain_text", "") for t in texts)


def extract_checkbox(prop: dict) -> bool:
    """Extract a boolean from a checkbox property."""
    return prop.get("checkbox", False)


def page_to_row(page: dict) -> dict:
    """Convert a Notion page object to a flat dict for CSV."""
    props = page.get("properties", {})
    return {
        "Company": extract_title(props.get("Company", {})),
        "Tier": extract_select(props.get("Tier", {})),
        "Total LCAs": extract_number(props.get("Total LCAs", {})),
        "Mktg LCAs": extract_number(props.get("Mktg LCAs", {})),
        "Median Salary": extract_number(props.get("Median Salary", {})),
        "Top Occupation": extract_rich_text(props.get("Top Occupation", {})),
        "Top City": extract_rich_text(props.get("Top City", {})),
        "Biz Mktg Sponsor": "Yes" if extract_checkbox(props.get("Biz Mktg Sponsor", {})) else "No",
    }


# ---------------------------------------------------------------------------
# Database discovery
# ---------------------------------------------------------------------------

def find_h1b_database(notion: NotionClient) -> str:
    """
    Search the workspace for the H1B Sponsors database and return its ID.

    The Notion API database ID is different from the collection:// ID used
    by the MCP connector. This helper finds it via workspace search.
    """
    results = notion.search(
        query="H1B Sponsors",
        filter_type="database",
        page_size=10,
    )
    for db in results:
        title_parts = db.get("title", [])
        title = "".join(t.get("plain_text", "") for t in title_parts)
        if "H1B" in title and "Sponsors" in title:
            db_id = db["id"]
            print(f"Found database: {title} (ID: {db_id})")
            return db_id

    raise RuntimeError(
        "Could not find 'H1B Sponsors' database. "
        "Make sure it is shared with your integration."
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Export H1B Sponsors FY2025 Notion database to CSV"
    )
    parser.add_argument(
        "--db-id",
        help="Notion database ID (UUID). If omitted, searches for it automatically.",
    )
    parser.add_argument(
        "-o", "--output",
        default=os.path.join(os.path.dirname(__file__), "h1b_sponsors_fy2025.csv"),
        help="Output CSV path (default: h1b_sponsors_fy2025.csv in same directory)",
    )
    parser.add_argument(
        "--token",
        help="Notion API token (defaults to NOTION_TOKEN env var)",
    )
    args = parser.parse_args()

    # Initialize client
    notion = NotionClient(token=args.token)

    # Find or use the database ID
    db_id = args.db_id or find_h1b_database(notion)

    # Query all rows (auto-paginates)
    print(f"Querying database {db_id} ...")
    pages = notion.db_query(
        db_id,
        sorts=[{"property": "Total LCAs", "direction": "descending"}],
    )
    print(f"  Retrieved {len(pages)} rows")

    # Convert to flat rows
    rows = [page_to_row(p) for p in pages]

    # Filter out rows with no company name (shouldn't happen, but just in case)
    rows = [r for r in rows if r["Company"]]
    print(f"  {len(rows)} rows with company names")

    # Write CSV
    fieldnames = [
        "Company", "Tier", "Total LCAs", "Mktg LCAs",
        "Median Salary", "Top Occupation", "Top City", "Biz Mktg Sponsor",
    ]
    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"  Written to: {args.output}")

    # Summary
    from collections import Counter
    tiers = Counter(r["Tier"] for r in rows)
    print("\nTier breakdown:")
    for tier, count in sorted(tiers.items()):
        print(f"  {tier}: {count}")
    print(f"  Total: {len(rows)}")


if __name__ == "__main__":
    main()
