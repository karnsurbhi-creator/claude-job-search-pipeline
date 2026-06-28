# 06 - Notion API Setup: Python Wrapper for Direct API Access

## Why You Need This

The Notion MCP connector that Claude uses has hard limitations:

- **25-result cap** on every database query. If your Jobs database has 200 rows, you only see 25.
- **No complex filters.** You cannot combine conditions like "H1B sponsor AND NYC AND score >= 7."
- **No bulk operations.** Creating or updating hundreds of rows one-by-one through the MCP is painfully slow and error-prone.
- **No recursive traversal.** You cannot walk a full page tree (page -> child blocks -> nested pages).

The `notion_wrapper/` folder contains a zero-dependency Python library that talks directly to the Notion REST API using only Python's standard library (`urllib`, `json`). It removes every one of these limitations.

**Files in `notion_wrapper/`:**

| File                 | Purpose                                              |
|----------------------|------------------------------------------------------|
| `notion_client.py`   | The library itself. Import `NotionClient` from here. |
| `examples.py`        | Runnable examples covering all major operations.     |
| `test_connection.py` | Connection test script (5 checks).                   |
| `README.md`          | Full API reference and usage documentation.          |


## Prerequisites

- **Python 3.7+** (check with `python3 --version`)
- **A Notion account** with at least one workspace


## Step 1: Create a Notion Integration

1. Go to [https://www.notion.so/my-integrations](https://www.notion.so/my-integrations)
2. Click **"New integration"**
3. Fill in the details:
   - **Name:** `Job Search Automation` (or whatever you prefer)
   - **Associated workspace:** Select your workspace
4. Under **Capabilities**, enable all three:
   - Read content
   - Update content
   - Insert content
5. Click **Save changes** (or **Submit**)
6. Copy the **Internal Integration Secret**. It starts with `ntn_`.

**SECURITY WARNING:** Never hardcode this token in any file you might share, commit to git, or paste into a chat. Always use an environment variable (see Step 3).


## Step 2: Share Databases with the Integration

Your integration cannot see anything in your workspace until you explicitly grant it access. You must do this for **every database** you want to query.

For each database:

1. Open the database page in Notion
2. Click the **three-dot menu** (***...***) in the top-right corner
3. Go to **Connections**
4. Search for your integration name (e.g., "Job Search Automation")
5. Click **Add** (or **Confirm**)

Repeat this for **all 8 databases** in the job search system. If you skip one, the wrapper will return empty results or a 404 error when you try to query it.

**Tip:** If you have a parent page that contains all your databases, sharing the parent page shares access to everything nested under it.


## Step 3: Set Up the Environment

### Copy the wrapper

Copy the `notion_wrapper/` folder into your project directory. The wrapper has zero external dependencies -- it uses only Python's built-in `urllib` and `json` modules. No `pip install` needed.

### Set the environment variable

Open your terminal and run:

```bash
export NOTION_TOKEN="ntn_your_token_here"
```

Replace `ntn_your_token_here` with the actual token you copied in Step 1.

### Make it persistent

The `export` command above only lasts for your current terminal session. To make it permanent, add it to your shell profile:

**For zsh (default on macOS):**
```bash
echo 'export NOTION_TOKEN="ntn_your_token_here"' >> ~/.zshrc
source ~/.zshrc
```

**For bash:**
```bash
echo 'export NOTION_TOKEN="ntn_your_token_here"' >> ~/.bashrc
source ~/.bashrc
```

### Security reminders

- NEVER commit the token to git. Add `.env` files or any token-containing files to `.gitignore`.
- NEVER paste the token into a shared document, chat message, or issue tracker.
- If you suspect the token has been exposed, immediately revoke it at [https://www.notion.so/my-integrations](https://www.notion.so/my-integrations) and create a new one.


## Step 4: Test the Connection

Run the test script to verify everything is wired up correctly:

```bash
cd notion_wrapper
python test_connection.py
```

**Expected output:** 5 tests passing, covering:

1. **Authentication** -- Confirms your token is valid
2. **Workspace search** -- Confirms the integration can see your workspace
3. **Database query** -- Confirms it can read at least one database
4. **Complex filter** -- Confirms multi-condition filtering works
5. **Page traversal** -- Confirms recursive block reading works

If any test fails, check:
- Is `NOTION_TOKEN` set in your current shell? (`echo $NOTION_TOKEN`)
- Did you share the databases with the integration? (Step 2)
- Is the token correct? (No extra spaces, starts with `ntn_`)


## Step 5: Find Your Database IDs

The Notion API uses **UUID-format database IDs** that are different from the `collection://` IDs used by the Notion MCP connector. You need the API IDs for the wrapper.

Run this to discover all databases your integration can access:

```python
from notion_client import NotionClient

notion = NotionClient()
databases = notion.search(filter_type="database")

for db in databases:
    title = "".join(t["plain_text"] for t in db.get("title", []))
    print(f"{title}: {db['id']}")
```

This will print something like:

```
Jobs: f7ebbfc3-2369-4c97-8183-022dd27faaac
Companies: a1b2c3d4-5678-90ab-cdef-1234567890ab
Contacts: ...
```

### API IDs vs. MCP IDs

These are two completely different ID systems:

| System          | ID Format                                      | Used By                        |
|-----------------|-------------------------------------------------|--------------------------------|
| Notion REST API | UUID like `f7ebbfc3-2369-4c97-8183-022dd27faaac` | The Python wrapper             |
| Notion MCP      | `collection://` prefix IDs                      | Scheduled tasks, Claude's MCP  |

The wrapper uses **API IDs**. The scheduled tasks use **`collection://` IDs**. Do not mix them up.


## What You Can Do With It

### Export entire databases to CSV (no 25-row limit)

```python
from notion_client import NotionClient

notion = NotionClient()
all_rows = notion.query_database("your-database-id")
# Returns ALL rows, automatically paginating past the API's 100-row page limit
```

### Complex queries with real filters

```python
# H1B sponsors in NYC with a score of 7 or higher
results = notion.query_database(
    "your-jobs-db-id",
    filter={
        "and": [
            {"property": "H1B Sponsor", "checkbox": {"equals": True}},
            {"property": "Location", "rich_text": {"contains": "NYC"}},
            {"property": "Score", "number": {"greater_than_or_equal_to": 7}}
        ]
    }
)
```

### Bulk create or update hundreds of rows

```python
# The wrapper handles rate limiting automatically (3 req/sec, auto-retry on 429)
for job in job_list:
    notion.create_page("your-jobs-db-id", properties={
        "Company": {"title": [{"text": {"content": job["company"]}}]},
        "Role": {"rich_text": [{"text": {"content": job["role"]}}]},
        "Status": {"select": {"name": "New"}}
    })
```

### Traverse full page trees

```python
# Get all blocks (including nested children) from a page
blocks = notion.get_block_children("page-id", recursive=True)
```

See `examples.py` and `README.md` in the `notion_wrapper/` folder for complete usage examples and the full API reference.


## Important Notes

### The wrapper runs on YOUR machine

The Python wrapper runs locally on your computer, not inside Claude's sandbox environment. Claude's sandbox cannot reach `api.notion.com` due to network restrictions. When Claude gives you wrapper code to run, you execute it in your own terminal.

### Rate limiting is built in

The Notion API enforces a rate limit of 3 requests per second. The wrapper handles this automatically:
- It spaces requests to stay under the limit
- If it receives a 429 (rate limited) response, it waits and retries automatically

You do not need to add your own sleep/retry logic.

### Scheduled tasks do NOT use this wrapper

The scheduled tasks (daily briefing email, Google Tasks sync, etc.) run through the **Notion MCP connector**, not through this Python wrapper. They are two separate systems:

| System                | Runs Where        | Uses              | Limitations                |
|-----------------------|-------------------|--------------------|----------------------------|
| Python wrapper        | Your machine      | Notion REST API    | None (full API access)     |
| Notion MCP connector  | Claude's sandbox  | MCP protocol       | 25-result cap, basic filters |
| Scheduled tasks       | Make.com          | Notion MCP connector | Same MCP limitations       |

Use the Python wrapper for your own scripts, data exports, bulk operations, and custom automation. The MCP connector and scheduled tasks handle the automated daily workflows.
