# Automated Job Search Pipeline with Claude — Complete Setup Guide

This guide walks you through building a fully automated, end-to-end job search system using Claude's Cowork mode. By the end, you'll have 6 scheduled tasks running daily that search job boards, parse email alerts, score and deduplicate leads, write them to a Notion tracker, auto-draft referral emails, and deliver you a daily briefing — all hands-free.

**This system is role-agnostic.** Whether you're a software engineer, product manager, data scientist, marketing manager, designer, or anything else — the setup adapts to your target roles, industries, and preferences. You'll configure everything once during setup.

---

## How It All Fits Together

```
 12:00 AM  ──▶  Indeed Visa Jobs       Searches Indeed for visa-sponsoring roles
  2:00 AM  ──▶  Tracker Linker         Links jobs to H1B sponsors + referrer contacts
  4:00 AM  ──▶  Referral Blurbs        Drafts referral emails for H1B-sponsor jobs
  7:00 AM  ──▶  Daily Job Scout        Main pipeline: search → score → dedupe → write
  8:00 AM  ──▶  Daily Briefing         Inbox scan + briefing → Notion + iMessage + email
  Sun 5 AM ──▶  Master Blurb Refresh   Regenerates referral templates from resume
```

Each task builds on the output of the ones before it. The staggered schedule ensures everything is ready by the time you wake up.

---

## Prerequisites

- **Claude Pro or Team plan** with Cowork mode enabled
- **Notion** workspace (free plan works)
- **Gmail** account
- **Claude connectors** (installed from Settings → Connectors):
  - Notion
  - Gmail
  - Indeed (job search)
  - Make / Integromat (optional — for sending emails; falls back to Gmail drafts)
  - iMessage (optional — for mobile push notifications)

---

## Step 1: Define Your Job Search Profile

Before anything else, decide what you're looking for. Create a file called `profile.md` in your Claude workspace folder. This file is the ground truth for all scoring and filtering decisions.

Use the template in **`02 - Profile Template.md`** (attached). Fill in every section — the automation reads this file on every run and uses it to score jobs, filter titles, and match companies.

The key sections:
- **Target Roles** — the exact job titles you want (e.g., "Software Engineer", "Data Scientist", "Product Manager")
- **Role Categories** — group your target roles into 3-7 buckets (e.g., "Frontend Engineering", "Full-Stack Engineering", "DevOps"). These become your Job Type categories and your referral blurb buckets.
- **Seniority range** — which levels to include (e.g., "Mid to Senior") and which to skip (e.g., "Intern, Junior, Director, VP")
- **Target Companies** — tiered by likelihood (high / medium / skip)
- **Location Preferences** — tiered by city preference
- **Must-have Skills** — what the scoring rubric checks for in JDs
- **Visa Requirements** — whether H1B sponsorship matters

---

## Step 2: Set Up Notion Databases

You need 8 databases. Use the prompts in **`03 - Notion Database Prompts.md`** (attached) — paste each prompt into Claude and it will create the database for you.

The databases:

| # | Database | Purpose |
|---|---|---|
| 1 | **Job Tracker** | Main tracker — all scored, qualified jobs land here |
| 2 | **H1B Sponsors** | Reference table of known visa sponsors (skip if visa not needed) |
| 3 | **Indeed Jobs Tracker** | Staging area for the visa-focused Indeed search |
| 4 | **Master Referral Blurbs** | 3-7 reusable referral email templates (one per role category) |
| 5 | **Referral Blurbs** | Output — personalized referral emails per job |
| 6 | **ReferrerList** | Companies where you have referral contacts |
| 7 | **Referrer Follow-ups** | Tracks follow-up cadence for referrers |
| 8 | **Task List** | Your to-do list for daily action items |

After creating each database, note down its **data source URL** (the `collection://` ID). You'll need these when setting up the scheduled tasks.

**How to find the data source URL:** Open the database in Notion, then in Claude Cowork, ask: "Fetch the page at [paste Notion page URL]". Claude will return the page content with a `<data-source url="collection://...">` tag — that's your data source ID.

---

## Step 3: Set Up Gmail Labels

Create this label hierarchy in Gmail:

```
Jobs/
├── Jobs/LinkedIn
├── Jobs/Glassdoor
├── Jobs/Indeed
└── (add more as needed)
```

Then create Gmail filters:
- From `jobs-noreply@linkedin.com` → label `Jobs/LinkedIn`
- From `noreply@glassdoor.com` → label `Jobs/Glassdoor`
- From `alert@indeed.com` → label `Jobs/Indeed`

Subscribe to job alerts on LinkedIn, Glassdoor, and Indeed for your target roles and locations.

---

## Step 4: Set Up Master Referral Blurbs

See **`04 - Master Blurb Setup Guide.md`** (attached) for full instructions.

The short version:
1. Create the Master Referral Blurbs database in Notion (from Step 2)
2. Add one row per role category from your profile (e.g., if your categories are "Frontend Engineering", "Backend Engineering", "DevOps" — create 3 rows)
3. For each row, write a **master blurb** — a reusable referral email template with placeholders `[Hiring Manager]`, `[Company]`, `[Role Title]`
4. The Weekly Master Blurb Refresh task (Task 6) will regenerate these from your resume every Sunday, but you need the initial versions to bootstrap the system

---

## Step 5: Install Claude Connectors

In Claude Desktop → Settings → Connectors, install:

1. **Notion** — Grant access to your workspace
2. **Gmail** — Connect your Gmail account
3. **Indeed** — For programmatic job searches
4. **Make** (optional) — For sending styled HTML briefing emails. Set up two Make scenarios:
   - Scenario A: A single "Send an email" module (Google Email v4)
   - Scenario B: A single "Create a task" module (Google Tasks v5)
5. **iMessage** (optional) — For mobile push notifications

---

## Step 6: Create the Scheduled Tasks

This is where the magic happens. You'll create 6 scheduled tasks in Claude Cowork using the exact prompts in **`05 - Scheduled Task Prompts.md`** (attached).

For each task:
1. Open Claude Cowork
2. Go to **New Task → Setup manually**
3. Enter the task name and cron schedule (or natural language like "every day at 7am")
4. Paste the corresponding SKILL.md content from `05 - Scheduled Task Prompts.md` as the task prompt
5. **Before pasting, customize the prompt**: replace all `[PLACEHOLDER]` values with your actual data source IDs, file paths, role categories, and search queries

The 6 tasks, in the order you should create them:

### Task 1: Daily Indeed Visa Jobs
- **Schedule:** Daily at 12 AM
- **Purpose:** Searches Indeed for visa-sponsoring roles, appends to the Indeed Jobs Tracker
- **Skip if:** You don't need visa sponsorship

### Task 2: Daily Tracker Linker
- **Schedule:** Daily at 2 AM
- **Purpose:** Links Job Tracker rows to their H1B sponsor record and referrer contact
- **Skip if:** You don't need visa sponsorship AND don't use the referrer system

### Task 3: Daily H1B Referral Blurbs
- **Schedule:** Daily at 4 AM
- **Purpose:** Auto-drafts referral emails for H1B-sponsor jobs using your master templates
- **Skip if:** You don't use the referral blurb system

### Task 4: Daily Job Scout (THE CORE TASK)
- **Schedule:** Weekdays at 7 AM
- **Purpose:** The main pipeline. Searches Indeed, parses Gmail alerts, scores jobs, deduplicates, writes to Notion, backfills older rows
- **Do not skip:** This is the heart of the system

### Task 5: Daily Job Search Briefing
- **Schedule:** Daily at 8 AM
- **Purpose:** Scans inbox for application updates, computes a full briefing, publishes to Notion + email + iMessage

### Task 6: Weekly Master Blurb Refresh
- **Schedule:** Sundays at 5 AM
- **Purpose:** Regenerates all master referral blurb templates from your latest resume
- **Skip if:** You don't use the referral blurb system

---

## Step 7: Customize Your Indeed Searches

In the Daily Job Scout task prompt, you'll see a section for Indeed searches. Customize these to match YOUR target roles and locations. The format is:

```
[Number]. "[Your Target Title]" — [City, State] or Remote, United States
```

Example for a software engineer:
```
1. "Software Engineer" — Remote, United States
2. "Senior Software Engineer" — Remote, United States
3. "Backend Engineer" — San Francisco, CA
4. "Frontend Engineer" — New York, NY
5. "Full Stack Engineer" — Seattle, WA
6. "Software Engineer" — Austin, TX
...
```

Example for a data scientist:
```
1. "Data Scientist" — Remote, United States
2. "Senior Data Scientist" — Remote, United States
3. "Machine Learning Engineer" — San Francisco, CA
4. "Data Analyst" — New York, NY
5. "Applied Scientist" — Seattle, WA
...
```

Aim for 10-20 searches covering your target titles × your preferred cities.

---

## Step 8: Set Up the Notion API Wrapper (Optional but Recommended)

The Notion MCP connector has a 25-result limit per query and no support for complex filters or bulk operations. For power users, a Python wrapper that talks directly to the Notion REST API removes all these limitations.

See **`06 - Notion API Setup.md`** (attached) for full instructions. The wrapper lives in the `notion_wrapper/` folder included in this package.

What the wrapper enables that the MCP can't do:
- Query ALL rows from a database (auto-paginates past the 25-result limit)
- Complex filters (AND/OR combinations, date ranges, numeric comparisons)
- Bulk create/update hundreds of pages with automatic rate limiting
- Recursive page tree traversal
- Full workspace search

You don't need this for the basic pipeline to work — the scheduled tasks use the Notion MCP connector. But if you want to build custom scripts (e.g., export your tracker to CSV, bulk-update statuses, run analytics), the wrapper is the way to go.

---

## Step 9: Test the System

1. **Run the Daily Job Scout manually** — In Cowork, open the task and click "Run now." Watch the output. It should:
   - Read your profile
   - Search Indeed
   - Parse Gmail alerts
   - Score and deduplicate
   - Write qualifying jobs to your Notion tracker
   - Save a summary file

2. **Check your Notion Job Tracker** — You should see new rows with all fields populated

3. **Run the Daily Briefing manually** — Verify it generates a briefing and sends you an email

4. Fix any issues (wrong data source IDs, missing labels, etc.) and re-run

---

## How the Scoring Rubric Works

Each job gets a score from 1 to 10:

| Category | Max Points | How It's Scored |
|---|---|---|
| **Title match** | 2 | How close is this to your target roles? Exact = 2, related = 1, poor = 0 |
| **Company match** | 3 | High-likelihood target = 3, Medium = 2, reputable = 1, skip list = 0 |
| **Skills overlap** | 2 | How many of your must-have skills appear in the JD? |
| **Location fit** | 1 | Tier 1 city or remote = 1.0, Tier 2 = 0.7, Tier 3 = 0.5 |
| **Role function fit** | 2 | How well does the role's function match your strengths and interests? |

Jobs scoring **>= 6** are written to the Notion tracker. Adjust this threshold based on the volume you want.

---

## How Job Type Classification Works

Jobs are classified into YOUR role categories (defined in your profile). The system checks in priority order and assigns the first match. You define the categories and their matching keywords.

Example for a marketing professional:
```
1. CSM — "Customer Success" in title
2. Vendor — "Vendor" or "Supplier" in title
3. Program — "Program Manager" in title
4. Marketing — "Product Marketing", "Digital Marketing", "Marketing Specialist"
5. Product — "Product Manager" (not Product Marketing)
6. Other Marketing — all other marketing titles
7. Others — everything else
```

Example for a software engineer:
```
1. Frontend — "Frontend", "Front-end", "React", "UI Engineer"
2. Backend — "Backend", "Back-end", "Server", "API Engineer"
3. Full Stack — "Full Stack", "Fullstack"
4. DevOps/Infra — "DevOps", "SRE", "Infrastructure", "Platform"
5. ML/AI — "Machine Learning", "ML Engineer", "AI Engineer"
6. Data — "Data Engineer", "Data Scientist", "Analytics"
7. Others — everything else
```

---

## How H1B Sponsor Matching Works

The system normalizes company names before matching:
1. Lowercase both names
2. Strip punctuation and leading "The"
3. Strip legal suffixes (Inc, LLC, Corp, Co, Ltd, LP, Holdings, Group, USA, US)
4. Collapse whitespace
5. Match if equal OR one contains the other as the core brand

Example: "Stripe, Inc." → "stripe" matches "Stripe" in the H1B database.

**Skip all H1B-related steps if you don't need visa sponsorship.** The system works fine without them.

---

## Maintenance

Once running, the system is mostly hands-free. Periodic maintenance:

- **Update profile.md** when your preferences change (new target roles, new cities, salary expectations)
- **Update target companies** as you discover new ones or want to skip others
- **Review the Notion tracker** daily — change Status on jobs you've applied to, rejected, etc.
- **Add referrer contacts** to the ReferrerList as you find them
- **Check the daily summary files** for any logged errors

---

## Troubleshooting

| Issue | Fix |
|---|---|
| No jobs found | Check Indeed search queries; broaden role titles or add cities |
| Gmail alerts not parsed | Verify label names match exactly; labels with slashes need quotes in queries |
| Notion writes fail | Confirm data source IDs are correct `collection://` format |
| Duplicate jobs appearing | The dedup step searches by Company + Role — ensure the tracker isn't empty |
| H1B lookups finding nothing | Populate the H1B Sponsors DB with data from h1bdata.info or DOL OFLC |
| Scoring too strict/lenient | Adjust the score threshold (default >= 6) or reweight the rubric |
| Make email fails | System falls back to Gmail draft automatically |

---

## File Structure

```
/Documents/Claude/Job Search/
├── profile.md                    ← Your job search profile (ground truth)
├── Summary/                      ← Daily summary markdown files
│   ├── Daily Job Scout Summary 2026-06-26.md
│   ├── Daily Tracker Linker 2026-06-26.md
│   └── ...
├── notion_wrapper/               ← Python Notion API wrapper (optional)
│   ├── notion_client.py          ← The wrapper library
│   ├── examples.py               ← Usage examples
│   ├── test_connection.py        ← Setup verification script
│   └── README.md                 ← API reference
└── Tutorial/                     ← This tutorial
    ├── 00 - HOWTO.md             ← Quick-start index (start here)
    ├── 01 - Complete Setup Guide.md
    ├── 02 - Profile Template.md
    ├── 03 - Notion Database Prompts.md
    ├── 04 - Master Blurb Setup Guide.md
    ├── 05 - Scheduled Task Prompts.md
    ├── 06 - Notion API Setup.md
    ├── 07 - Blog Post.md
    └── h1b_sponsors_fy2025.csv   ← Pre-built H1B sponsor data
```

---

*Built with Claude Cowork scheduled tasks, Notion, Gmail, Indeed, and Make.*
