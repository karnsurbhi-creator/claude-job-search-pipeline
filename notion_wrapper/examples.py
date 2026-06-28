"""
Examples: Using the Notion Python Wrapper
==========================================
Real-world examples using Surbhi's Job Tracker setup.
Replace IDs with your own.
"""

from notion_client import NotionClient, build_properties, read_all_properties, F, S

# ------------------------------------------------------------------ #
#  Setup                                                               #
# ------------------------------------------------------------------ #

notion = NotionClient("ntn_your_token_here")
# Or set NOTION_TOKEN env var and just: notion = NotionClient()

JOB_TRACKER_DB = "f7ebbfc3-2369-4c97-8183-022dd27faaac"
H1B_SPONSORS_DB = "e046481c-8655-4bcb-aa4b-444efe93ce7f"  # Update if different


# ------------------------------------------------------------------ #
#  1. Query with filters — no more 25-result semantic search limit     #
# ------------------------------------------------------------------ #

# Get ALL "New" jobs with Fit Score >= 7, sorted by score
high_score_jobs = notion.db_query(
    JOB_TRACKER_DB,
    filter=F.and_(
        F.select("Status", "equals", "New"),
        F.number("Fit Score", "greater_than_or_equal_to", 7),
    ),
    sorts=[S.desc("Fit Score")],
)

print(f"Found {len(high_score_jobs)} high-scoring new jobs:")
for job in high_score_jobs:
    props = read_all_properties(job)
    print(f"  {props['Fit Score']}/10  {props['Role']} @ {props['Company']}")


# ------------------------------------------------------------------ #
#  2. Get ALL rows (no limit) — paginated automatically                #
# ------------------------------------------------------------------ #

all_jobs = notion.db_query_all(JOB_TRACKER_DB)
print(f"\nTotal jobs in tracker: {len(all_jobs)}")

# Count by status
from collections import Counter
status_counts = Counter(read_all_properties(j).get("Status") for j in all_jobs)
print("Pipeline:")
for status, count in status_counts.most_common():
    print(f"  {status}: {count}")


# ------------------------------------------------------------------ #
#  3. Complex filters — things the MCP can't do                        #
# ------------------------------------------------------------------ #

# H1B sponsors in SF Bay Area or NYC, not yet applied
target_jobs = notion.db_query(
    JOB_TRACKER_DB,
    filter=F.and_(
        F.checkbox("H1B Sponsor", "equals", True),
        F.select("Status", "equals", "New"),
        F.or_(
            F.select("Region", "equals", "SF Bay Area"),
            F.select("Region", "equals", "NYC"),
        ),
    ),
    sorts=[S.desc("Fit Score")],
)
print(f"\nH1B sponsor jobs in SF/NYC: {len(target_jobs)}")


# Jobs found in the last 7 days
from datetime import datetime, timedelta
week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")

recent_jobs = notion.db_query(
    JOB_TRACKER_DB,
    filter=F.date("Date Found", "on_or_after", week_ago),
    sorts=[S.desc("Date Found")],
)
print(f"Jobs found in last 7 days: {len(recent_jobs)}")


# ------------------------------------------------------------------ #
#  4. Bulk create — add many jobs at once                              #
# ------------------------------------------------------------------ #

# First, get the database schema for property type mapping
schema = notion.get_database(JOB_TRACKER_DB)["properties"]

new_jobs = [
    build_properties(schema, {
        "Role": "Senior Software Engineer",
        "Company": "Acme Corp",
        "Source": "LinkedIn",
        "Status": "New",
        "Region": "Remote-US",
        "Remote": True,
        "H1B Sponsor": False,
        "Location": "Remote",
        "Fit Score": 8,
        "Key Match": "Remote SWE + Python + distributed systems",
        "Job URL": "https://linkedin.com/jobs/view/123",
        "Next Step": "Apply direct",
        "Date Found": "2026-06-28",
    }),
    build_properties(schema, {
        "Role": "Backend Engineer",
        "Company": "Widget Inc",
        "Source": "Indeed",
        "Status": "New",
        "Region": "NYC",
        "Remote": False,
        "H1B Sponsor": True,
        "Location": "New York, NY",
        "Fit Score": 7,
        "Key Match": "Backend + Go + fintech",
        "Job URL": "https://indeed.com/job/456",
        "Next Step": "Find referrer",
        "Date Found": "2026-06-28",
    }),
]

result = notion.bulk_create_pages(JOB_TRACKER_DB, new_jobs)
print(f"\nBulk create: {len(result['created'])} created, {len(result['errors'])} errors")


# ------------------------------------------------------------------ #
#  5. Bulk update — mark jobs as applied, update scores, etc.          #
# ------------------------------------------------------------------ #

# Find all "New" jobs at Google and mark as "Find referrer"
google_jobs = notion.db_query(
    JOB_TRACKER_DB,
    filter=F.and_(
        F.rich_text("Company", "contains", "Google"),
        F.select("Status", "equals", "New"),
    ),
)

updates = [
    (
        job["id"],
        build_properties(schema, {"Status": "Find referrer", "Next Step": "Ask Sandip"}),
    )
    for job in google_jobs
]

if updates:
    result = notion.bulk_update_pages(updates)
    print(f"Updated {len(result['updated'])} Google jobs to 'Find referrer'")


# ------------------------------------------------------------------ #
#  6. H1B sponsor lookup — check a company directly                    #
# ------------------------------------------------------------------ #

def check_h1b_sponsor(company_name: str) -> bool:
    """Check if a company is in the H1B sponsors database."""
    # Normalize the search
    normalized = company_name.lower().strip()

    results = notion.db_query(
        H1B_SPONSORS_DB,
        filter=F.title("Company", "contains", normalized),
    )

    if not results:
        # Try shorter name (e.g., "Amazon" instead of "Amazon.com")
        short = normalized.split(".")[0].split(",")[0].strip()
        if short != normalized:
            results = notion.db_query(
                H1B_SPONSORS_DB,
                filter=F.title("Company", "contains", short),
            )

    return len(results) > 0


print(f"\nAmazon sponsors H1B: {check_h1b_sponsor('Amazon')}")
print(f"Google sponsors H1B: {check_h1b_sponsor('Google')}")


# ------------------------------------------------------------------ #
#  7. Traverse a page tree                                             #
# ------------------------------------------------------------------ #

def print_page_tree(blocks, indent=0):
    """Print the block tree of a page."""
    for block in blocks:
        prefix = "  " * indent
        block_type = block["type"]
        # Extract text content if available
        content = ""
        if block_type in block and "rich_text" in block.get(block_type, {}):
            content = " ".join(
                t["plain_text"] for t in block[block_type]["rich_text"]
            )
        print(f"{prefix}[{block_type}] {content[:80]}")
        if block.get("children_blocks"):
            print_page_tree(block["children_blocks"], indent + 1)


# Traverse the Daily Briefing page
# briefing_tree = notion.traverse_page("377bd18e-f3fd-8162-b8d0-f352c20f302b")
# print_page_tree(briefing_tree)


# ------------------------------------------------------------------ #
#  8. Search the workspace                                             #
# ------------------------------------------------------------------ #

# Find all databases
databases = notion.search(filter_type="database")
print(f"\nDatabases in workspace: {len(databases)}")
for db in databases[:5]:
    title = "".join(t["plain_text"] for t in db.get("title", []))
    print(f"  {title} ({db['id']})")

# Search for pages mentioning "referral"
referral_pages = notion.search("referral", filter_type="page", max_pages=1)
print(f"\nPages mentioning 'referral': {len(referral_pages)}")
