# Notion Database Creation Prompts

Paste each prompt into Claude Cowork to create the database. After creating each one, note down its **data source URL** (`collection://...` ID) — you'll need these for the scheduled task prompts.

---

## Database 1: Job Tracker (Main)

```
Create a Notion database called "Job Tracker" with the following properties:

- **Role** (title) — the job title
- **Company** (text) — company name
- **Source** (select) — options: Indeed, LinkedIn, Glassdoor, Wellfound, BuiltIn, Referral, Direct
- **Status** (select) — options: New, Find referrer, Follow up with Referrer, Applied, Follow up with HR, Rejected at Application, Interview, Moving to next round, Rejected after Round 1, Rejected
- **Region** (select) — options: Remote-US, NYC, SF Bay Area, LA, Austin, Chicago, Boston, Seattle, Other US
- **Job Type** (select) — options: [REPLACE WITH YOUR ROLE CATEGORIES FROM PROFILE, e.g.: Frontend, Backend, Full Stack, DevOps, ML/AI, Others]
- **Remote** (checkbox)
- **H1B Sponsor** (checkbox)
- **Location** (text) — city, state
- **Salary Range** (text)
- **Key Match** (text) — short fit summary (2-3 strongest reasons)
- **Job URL** (url)
- **Fit Score** (number) — 1 to 10
- **Notes** (text)
- **Next Step** (text) — recommended action
- **Date Found** (date)
- **Cover Letter** (url) — links to referral blurb page
- **Date Applied** (date)

Create these views:
- "All Jobs" — table view, sorted by Date Found descending
- "To Apply" — filtered to Status = "New", sorted by Fit Score descending
- "Pipeline" — table view, grouped by Status
- "H1B Sponsors" — filtered to H1B Sponsor = checked, sorted by Fit Score descending

Set the default view to "To Apply".
```

**After creation:** Two relation properties will be added later once the H1B Sponsors and ReferrerList databases exist:
- **H1B Sponsor Link** (relation → H1B Sponsors DB)
- **Referrer Link** (relation → ReferrerList DB)

---

## Database 2: H1B Sponsors — FY2025

*Skip this database entirely if you don't need visa sponsorship.*

```
Create a Notion database called "H1B Sponsors — FY2025" with:

- **Company** (title) — the sponsor company name as it appears in USCIS records (e.g., "Amazon.Com Services Llc", "Google Llc")
- **Tier** (select) — options: Tier 1, Tier 2, Tier 3, Top Sponsor (non-SDE), Biz/Finance Only
- **Total LCAs** (number) — total labor condition applications filed
- **Mktg LCAs** (number) — marketing-related LCAs (optional, set to 0 if not relevant)
- **Median Salary** (number) — median salary offered
- **Top Occupation** (text) — most common job title filed
- **Top City** (text) — most common filing city
- **Biz Mktg Sponsor** (checkbox) — whether they sponsor business/marketing roles

After creation, import the attached CSV file `h1b_sponsors_fy2025.csv` to populate the database.
```

**Populating the database:** A pre-built CSV with 320 H1B sponsors is included in this tutorial package (`h1b_sponsors_fy2025.csv`). To import it:

1. Open the newly created H1B Sponsors database in Notion
2. Click the `•••` menu at the top right → **Import** → **CSV**
3. Upload `h1b_sponsors_fy2025.csv`
4. Notion will auto-map columns to properties. Verify the mapping looks correct and confirm.

The CSV was built from public DOL OFLC disclosure data and includes the top 320 sponsors sorted by total LCA filings. If you want to build your own or add more sponsors, you can also check [h1bdata.info](https://www.h1bdata.info) or the official DOL OFLC site.

---

## Database 3: Indeed Jobs Tracker

*Skip if you don't need the visa-focused Indeed search.*

```
Create a Notion database called "Indeed Jobs Tracker" with:

- **Role** (title)
- **Company** (text)
- **Location** (text)
- **Job Type** (select) — options: [SAME AS YOUR JOB TRACKER OPTIONS]
- **Job URL** (url) — the Indeed apply URL
- **H1B Sponsor** (checkbox)
- **Visa Likely** (checkbox)
- **Salary Range** (text)
- **Date Found** (date)
- **Date Posted** (date)
- **Source** (select) — default "Indeed"
- **Status** (select) — options: New, Reviewed, Added to Tracker
- **Region** (select) — options: Remote-US, NYC, SF Bay Area, LA, Austin, Chicago, Boston, Seattle, Other US
- **Key Match** (text)
- **Notes** (text)
```

---

## Database 4: Master Referral Blurbs

```
Create a Notion database called "Master Referral Blurbs" with:

- **Bucket** (title) — the role category name
- **Classification Keywords** (text) — keywords/titles that map a job to this bucket
- **Master Blurb** (text) — the reusable referral email template

Then add one row per role category. My categories are:
[REPLACE WITH YOUR CATEGORIES, e.g.:]
1. Bucket: "Frontend Engineering", Keywords: "Frontend, Front-end, React, UI Engineer, Web Developer"
2. Bucket: "Backend Engineering", Keywords: "Backend, Back-end, Server, API, Systems Engineer, Go, Java"
3. Bucket: "Full Stack Engineering", Keywords: "Full Stack, Fullstack, Software Engineer"
4. Bucket: "DevOps / Platform", Keywords: "DevOps, SRE, Infrastructure, Platform, Cloud"
5. Bucket: "ML / AI", Keywords: "Machine Learning, ML, AI, Data Science, Applied Scientist"

Leave the Master Blurb column empty for now — we'll fill it in the next step.
```

---

## Database 5: Referral Blurbs (Output)

```
Create a Notion database called "Referral Blurbs" with:

- **Company** (title)
- **Job URL** (url) — link to the job posting
- **Referral Blurb** (text) — the personalized referral email
- **Referrer Name** (text) — the person who will send it
```

---

## Database 6: ReferrerList

```
Create a Notion database called "ReferrerList" with:

- **Company** (title) — the company name
- **Referrer** (text) — name of your contact at this company (leave empty if you still need to find one)
- **LinkedIn Profile** (url) — LinkedIn profile URL of the referrer
- **Connection Strength** (select) — options: Strong, Moderate, Weak
- **Notes** (text) — how you know them, last contact date, etc.
```

Populate this with companies where you have connections who might refer you.

### Importing from LinkedIn

If you have a LinkedIn connections export (CSV), you can bulk-import referrers:

1. **Export from LinkedIn:** Go to LinkedIn → Settings → Data Privacy → Get a copy of your data → Select "Connections" → Download. You'll get a CSV with columns like First Name, Last Name, Company, Position, Connected On, Email Address.

2. **Prepare the CSV:** Open the LinkedIn CSV and keep only rows where the Company matches companies you're interested in. Rename columns to match your database:
   - Combine "First Name" + "Last Name" → **Referrer**
   - "Company" → **Company**
   - Build the LinkedIn profile URL if available, or leave **LinkedIn Profile** blank

3. **Import into Notion:** Open the ReferrerList database → `•••` menu → **Import** → **CSV** → Upload your prepared CSV.

4. **Deduplicate:** After import, check for duplicate company rows and merge them (keep the referrer with the stronger connection).

Alternatively, paste this prompt into Claude Cowork after uploading your LinkedIn CSV:

```
I've uploaded my LinkedIn connections CSV. Please:
1. Read the CSV file
2. For each connection, check if their company exists in my ReferrerList Notion database ([REFERRERLIST_DS])
3. If the company already has a row, skip it (unless the current row has no Referrer — then fill it in)
4. If the company doesn't exist, create a new row with Company = their company, Referrer = their full name
5. Only add connections at companies that are likely to have roles matching my profile
```

---

## Database 7: Referrer Follow-ups

```
Create a Notion database called "Referrer Follow-ups" with:

- **Role** (title)
- **Company** (text)
- **Job Link** (url)
- **Last Follow-up** (date)
- **Next Due** (date)
- **Status** (select) — options: To Do, In Progress, Done
- **Notes** (text)
- **Job** (relation) — link to Job Tracker database
```

---

## Database 8: Task List

```
Create a Notion database called "Task List" with:

- **Name** (title)
- **Status** (status) — options: To Do, In progress, Done
```

This is a simple to-do list. The Daily Briefing task creates action items here (recruiter calls, interview prep, emails to review).

---

## After Creating All Databases

### 1. Connect Relations Between Databases

The Job Tracker needs relation properties that link to the H1B Sponsors and ReferrerList databases. Paste this prompt into Claude Cowork:

```
I've created all my job search databases in Notion. Please add these relation properties to my Job Tracker database:

1. Add a relation property called "H1B Sponsor Link" on the Job Tracker that links to my "H1B Sponsors — FY2025" database. This should be a one-way relation (no reverse property needed).

2. Add a relation property called "Referrer Link" on the Job Tracker that links to my "ReferrerList" database. This should also be a one-way relation.

Please find both databases by searching Notion for their names, then add the relation properties to the Job Tracker.
```

**Why relations matter:** Once connected, the Daily Tracker Linker task (Task 2) will automatically link each job to its H1B sponsor record and your referrer contact. This lets you see at a glance which jobs have sponsors and which have referrers.

### 2. Note Down Every Data Source URL

For each database, ask Claude: "Fetch the page at [Notion URL]" and look for `<data-source url="collection://...">` in the response. You'll need these IDs for the scheduled task prompts:

```
Job Tracker:           collection://[your-id-here]
H1B Sponsors:          collection://[your-id-here]
Indeed Jobs Tracker:    collection://[your-id-here]
Master Referral Blurbs: collection://[your-id-here]
Referral Blurbs:       collection://[your-id-here]
ReferrerList:          collection://[your-id-here]
Referrer Follow-ups:   collection://[your-id-here]
Task List:             collection://[your-id-here]
```

**Tip:** You can also find data source IDs by pasting this prompt:

```
Search Notion for all my databases. For each one, tell me its name and data source URL (the collection:// ID).
```
