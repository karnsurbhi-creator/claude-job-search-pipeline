# Notion API Python Wrapper

Zero-dependency Python client for the Notion API. No `pip install` needed — uses only stdlib (`urllib`, `json`).

## Why this exists

The Notion MCP connector has limitations:
- Semantic search caps at 25 results per query
- No real database filtering (no SQL without Business plan + Notion AI)
- No bulk operations
- No recursive page traversal
- Can't combine multiple filter conditions

This wrapper talks directly to the Notion REST API and removes all those limits.

## Setup

1. Create a Notion integration at https://www.notion.so/my-integrations
2. Copy the "Internal Integration Secret" (starts with `ntn_`)
3. In Notion, share each database/page with your integration (click ••• → Connections → Add your integration)

```bash
export NOTION_TOKEN="ntn_your_token_here"
python test_connection.py
```

## Quick start

```python
from notion_client import NotionClient, read_all_properties, F, S

notion = NotionClient()  # reads NOTION_TOKEN env var

# Query with filters + sorts (auto-paginates, no 25-result limit)
jobs = notion.db_query(
    "your-database-id",
    filter=F.and_(
        F.select("Status", "equals", "New"),
        F.number("Fit Score", "greater_than_or_equal_to", 7),
    ),
    sorts=[S.desc("Fit Score")],
)

# Read properties as plain Python values
for job in jobs:
    props = read_all_properties(job)
    print(f"{props['Fit Score']}/10  {props['Role']} @ {props['Company']}")

# Bulk create
from notion_client import build_properties
schema = notion.get_database("db-id")["properties"]
rows = [
    build_properties(schema, {"Name": "Job 1", "Score": 8}),
    build_properties(schema, {"Name": "Job 2", "Score": 6}),
]
notion.bulk_create_pages("db-id", rows)
```

## Files

| File | What it does |
|---|---|
| `notion_client.py` | The wrapper — all classes and helpers in one file |
| `examples.py` | Real-world usage examples |
| `test_connection.py` | Run this to verify your setup works |

## API Reference

### NotionClient

| Method | Description |
|---|---|
| `get_page(id)` | Get a page |
| `create_page(parent, properties)` | Create a page |
| `update_page(id, properties)` | Update page properties |
| `archive_page(id)` | Soft-delete a page |
| `get_database(id)` | Get database schema |
| `db_query(id, filter, sorts)` | Query with filters (auto-paginates) |
| `db_query_all(id)` | Get ALL rows |
| `get_block_children(id)` | Get block children |
| `traverse_page(id)` | Recursively get entire page tree |
| `search(query)` | Search workspace |
| `bulk_create_pages(db_id, rows)` | Create many pages with rate limiting |
| `bulk_update_pages(updates)` | Update many pages with rate limiting |
| `bulk_archive_pages(ids)` | Archive many pages |

### Filter builder (F)

```python
F.select("Status", "equals", "New")
F.number("Score", "greater_than", 5)
F.checkbox("Done", "equals", True)
F.date("Due", "on_or_after", "2025-01-01")
F.rich_text("Company", "contains", "Google")
F.relation("Link", "is_not_empty")
F.and_(filter1, filter2)     # AND
F.or_(filter1, filter2)      # OR
```

### Sort builder (S)

```python
S.desc("Fit Score")
S.asc("Date Found")
S.created_desc()
S.edited_asc()
```

### Property helpers

```python
# Write: Python values → Notion format
schema = notion.get_database("db-id")["properties"]
props = build_properties(schema, {"Name": "Test", "Score": 8, "Done": True})

# Read: Notion format → Python values
page = notion.get_page("page-id")
values = read_all_properties(page)  # {"Name": "Test", "Score": 8, "Done": True}
```
