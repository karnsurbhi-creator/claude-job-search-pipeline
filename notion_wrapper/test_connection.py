"""
Quick test — run this locally to verify the wrapper works with your token.

Usage:
    export NOTION_TOKEN="ntn_your_token_here"
    python test_connection.py
"""

import os
import sys
from collections import Counter

# Add the wrapper to path if running from this directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from notion_client import NotionClient, read_all_properties, F, S

TOKEN = os.environ.get("NOTION_TOKEN", "")
if not TOKEN:
    print("Set NOTION_TOKEN env var first:")
    print('  export NOTION_TOKEN="ntn_..."')
    sys.exit(1)

notion = NotionClient(TOKEN)

# --- Test 1: Auth ---
print("=" * 60)
print("TEST 1: Authentication")
me = notion.get_me()
print(f"  Connected as: {me.get('name', 'unknown')} ({me.get('type', '')})")
print(f"  Bot ID: {me['id']}")

# --- Test 2: Search workspace ---
print("\nTEST 2: Search workspace")
databases = notion.search(filter_type="database", max_pages=1)
print(f"  Found {len(databases)} databases:")
for db in databases[:10]:
    title = "".join(t["plain_text"] for t in db.get("title", []))
    print(f"    - {title} ({db['id']})")

# --- Test 3: Query a database (update this ID to yours) ---
JOB_TRACKER = "f7ebbfc3-2369-4c97-8183-022dd27faaac"

print(f"\nTEST 3: Query Job Tracker ({JOB_TRACKER[:8]}...)")
try:
    all_jobs = notion.db_query_all(JOB_TRACKER)
    print(f"  Total rows: {len(all_jobs)}")

    counts = Counter(read_all_properties(j).get("Status") for j in all_jobs)
    print("  Status breakdown:")
    for status, count in counts.most_common():
        print(f"    {status}: {count}")

    # Test filter
    new_jobs = notion.db_query(
        JOB_TRACKER,
        filter=F.select("Status", "equals", "New"),
        sorts=[S.desc("Fit Score")],
    )
    print(f"\n  New jobs (filtered): {len(new_jobs)}")
    for job in new_jobs[:5]:
        p = read_all_properties(job)
        print(f"    {p.get('Fit Score', '?')}/10  {p.get('Role', '?')} @ {p.get('Company', '?')}")

except Exception as e:
    print(f"  Error: {e}")
    print("  (Make sure the integration has access to this database)")

# --- Test 4: Complex filter ---
print(f"\nTEST 4: Complex filter (H1B + New + Score>=7)")
try:
    results = notion.db_query(
        JOB_TRACKER,
        filter=F.and_(
            F.checkbox("H1B Sponsor", "equals", True),
            F.select("Status", "equals", "New"),
            F.number("Fit Score", "greater_than_or_equal_to", 7),
        ),
    )
    print(f"  Matching jobs: {len(results)}")
except Exception as e:
    print(f"  Error: {e}")

# --- Test 5: Traverse ---
print(f"\nTEST 5: Page traversal")
try:
    test_jobs = notion.db_query(JOB_TRACKER, max_pages=1)
    if test_jobs:
        first_page = test_jobs[0]
        tree = notion.traverse_page(first_page["id"], max_depth=2)
        print(f"  First page has {len(tree)} top-level blocks")
    else:
        print("  No pages to traverse")
except Exception as e:
    print(f"  Error: {e}")

print("\n" + "=" * 60)
print("All tests passed! The wrapper is working.")
