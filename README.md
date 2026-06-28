# Claude Job Search Pipeline

A fully automated, end-to-end job search system built on [Claude Cowork](https://claude.ai). Six scheduled tasks run overnight — searching job boards, parsing email alerts, scoring and deduplicating leads, writing them to Notion, auto-drafting referral emails, and delivering a daily briefing — so you wake up to a populated tracker instead of spending hours scrolling.

**Role-agnostic.** Works for software engineers, product managers, data scientists, marketers, designers — any job function. You configure your roles, companies, cities, and skills once; the system adapts.

---

## What It Does

```
12:00 AM  →  Indeed Visa Jobs       Search Indeed for visa-sponsoring roles
 2:00 AM  →  Tracker Linker         Link jobs to H1B sponsors + referrer contacts
 4:00 AM  →  Referral Blurbs        Auto-draft referral emails using master templates
 7:00 AM  →  Daily Job Scout        Main pipeline: Indeed + Gmail → score → dedupe → Notion
 8:00 AM  →  Daily Briefing         Inbox scan + full briefing → Notion + email
 Sun 5AM  →  Master Blurb Refresh   Regenerate referral templates from your resume
```

Each task builds on the previous one. By 8 AM, your Notion tracker has new scored leads, referral emails are drafted, and a briefing is in your inbox.

## Key Features

- **Multi-source aggregation** — Indeed API searches + Gmail alert parsing (LinkedIn, Glassdoor, etc.)
- **Smart scoring** — 10-point rubric: title match, company tier, skills overlap, location fit, role function fit
- **Cross-source deduplication** — title normalization, company normalization, existing tracker checks
- **H1B sponsor matching** — 320-company database with fuzzy name matching (optional, skip if not needed)
- **Two-layer referral blurbs** — master templates per role category, daily personalization per job
- **Daily briefing** — inbox triage, pipeline stats, referrer suggestions, follow-up reminders
- **Notion API wrapper** — zero-dependency Python client that removes MCP limitations (25-result cap, no filters, no bulk ops)

## Setup (~1-2 hours)

Start with [`tutorial/00 - HOWTO.md`](tutorial/00%20-%20HOWTO.md) for the quick-start guide.

The full setup:

1. **Define your profile** — Fill out the [Profile Template](tutorial/02%20-%20Profile%20Template.md) with your target roles, companies, cities, and skills
2. **Create Notion databases** — 8 databases using copy-paste [prompts](tutorial/03%20-%20Notion%20Database%20Prompts.md)
3. **Set up referral blurbs** — Follow the [Master Blurb Setup Guide](tutorial/04%20-%20Master%20Blurb%20Setup%20Guide.md)
4. **Create scheduled tasks** — 6 tasks using the [Scheduled Task Prompts](tutorial/05%20-%20Scheduled%20Task%20Prompts.md)
5. **Optional: Notion API wrapper** — [Setup guide](tutorial/06%20-%20Notion%20API%20Setup.md) for power users

See the [Complete Setup Guide](tutorial/01%20-%20Complete%20Setup%20Guide.md) for the full walkthrough.

## Prerequisites

- **Claude Pro or Team** with Cowork mode enabled
- **Notion** workspace (free plan works)
- **Gmail** account with job alert labels
- **Claude connectors**: Notion, Gmail, Indeed
- **Optional**: Make (Integromat) for styled emails, iMessage for mobile notifications

## Repository Structure

```
├── README.md
├── tutorial/
│   ├── 00 - HOWTO.md                    ← Start here
│   ├── 01 - Complete Setup Guide.md     ← Full walkthrough
│   ├── 02 - Profile Template.md         ← Fill-in template for your preferences
│   ├── 03 - Notion Database Prompts.md  ← Copy-paste prompts for 8 databases
│   ├── 04 - Master Blurb Setup Guide.md ← Referral blurb system setup
│   ├── 05 - Scheduled Task Prompts.md   ← All 6 task prompts with placeholders
│   ├── 06 - Notion API Setup.md         ← Python wrapper setup (optional)
│   ├── 07 - Blog Post.md               ← Detailed write-up of the project
│   ├── h1b_sponsors_fy2025.csv          ← Pre-built H1B sponsor data (320 companies)
│   └── export_h1b.py                    ← Script to export H1B data from Notion
└── notion_wrapper/
    ├── notion_client.py                 ← Zero-dependency Notion API wrapper
    ├── examples.py                      ← Real-world usage examples
    ├── test_connection.py               ← Setup verification script
    └── README.md                        ← API reference
```

## The Scoring Rubric

| Category | Max Points | Description |
|---|---|---|
| Title match | 2 | How close to your target roles |
| Company match | 3 | High-tier target = 3, medium = 2, reputable = 1 |
| Skills overlap | 2 | Must-have skills found in the JD |
| Location fit | 1 | Tier 1 city or remote = 1.0, Tier 2 = 0.7, Tier 3 = 0.5 |
| Role function fit | 2 | Alignment with your stated strengths |

Jobs scoring **≥ 6** are written to the tracker. Adjust the threshold for more or fewer leads.

## Blog Post

Read the full story in [`tutorial/07 - Blog Post.md`](tutorial/07%20-%20Blog%20Post.md) — a detailed write-up covering the architecture, technical challenges, and lessons learned.

## License

MIT
