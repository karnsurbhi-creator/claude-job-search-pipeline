# Job Search Automation -- Quick Start

## What This Is

A fully automated job search pipeline built on Claude Cowork. It searches job boards, parses email alerts, scores and deduplicates leads, writes everything to Notion, auto-drafts referral emails, and delivers daily briefings -- all without manual intervention. The system is role-agnostic: swap in your own profile and it works for any job function.

## What's In The Box

| File | Description |
|------|-------------|
| `00 - HOWTO.md` | This file. Start here. |
| `01 - Complete Setup Guide.md` | Full walkthrough: prerequisites, 9 setup steps, scoring rubric, classification logic, H1B matching, troubleshooting. |
| `02 - Profile Template.md` | Fill-in template for your job search preferences -- roles, target companies, skills, locations, seniority. |
| `03 - Notion Database Prompts.md` | Copy-paste prompts to create all 8 Notion databases, plus relation setup and data source ID discovery. |
| `04 - Master Blurb Setup Guide.md` | How the two-layer referral blurb system works, with an automated prompt to generate initial blurbs from your resume. |
| `05 - Scheduled Task Prompts.md` | Exact SKILL.md prompts for all 6 scheduled tasks, with placeholder values to customize. |
| `06 - Notion API Setup.md` | Optional Python wrapper for the Notion REST API (removes MCP limitations). |
| `07 - Blog Post.md` | Detailed blog post about the project -- full story and design rationale. |
| `h1b_sponsors_fy2025.csv` | Pre-built CSV of 320 H1B sponsors for import into Notion. |
| `../notion_wrapper/` | Python Notion API wrapper (notion_client.py, examples.py, test_connection.py, README.md). |

## Setup Order

1. **Read the full guide.** Open `01 - Complete Setup Guide.md` and read it end to end. This gives you the full picture before you start building.

2. **Define your profile.** Fill out `02 - Profile Template.md` with your target roles, companies, skills, locations, and seniority level. The scheduled tasks pull from this.

3. **Create Notion databases.** Follow the prompts in `03 - Notion Database Prompts.md` to create all 8 databases, set up relations between them, and find your data source IDs.

4. **Generate master blurbs.** Follow `04 - Master Blurb Setup Guide.md` to set up the two-layer referral blurb system and generate your initial blurbs from your resume.

5. **Create scheduled tasks.** Use the prompts in `05 - Scheduled Task Prompts.md` to set up all 6 scheduled tasks. For each one: go to New Task, select Setup manually, and paste the prompt with your customized values.

6. **(Optional) Set up the Python API wrapper.** If you want direct Notion API access without MCP limitations, follow `06 - Notion API Setup.md` and the instructions in `../notion_wrapper/README.md`.

7. **Test the system.** Run each scheduled task manually once and verify the output lands correctly in your Notion databases.

## Prerequisites

- **Claude Pro or Team plan** with Cowork enabled
- **Notion workspace** (free tier works)
- **Gmail account** for email alert parsing and referral drafts
- **Claude connectors:** Notion, Gmail, and Indeed (required)
- **Optional connectors:** Make (for advanced automations), iMessage (for notifications)

## Time Estimate

About 1-2 hours for initial setup. After that, the system runs on autopilot.

## Questions?

Read the blog post (`07 - Blog Post.md`) for the full story, design decisions, and rationale behind each component.
