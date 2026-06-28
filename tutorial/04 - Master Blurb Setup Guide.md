# Master Referral Blurb Setup Guide

The referral blurb system auto-generates personalized "introduction emails" for each job in your tracker that has H1B sponsorship. A referrer (or you) can send these to hiring managers or recruiters to get your foot in the door.

The system has two layers:
1. **Master blurbs** — reusable templates, one per role category. Written once, refreshed weekly from your resume.
2. **Personalized blurbs** — generated daily by filling in company/role and optionally tweaking based on the actual JD.

---

## How It Works

```
Your Resume
    ↓ (Weekly Refresh — Sundays)
Master Blurbs (one per role category)
    ↓ (Daily Blurb Generator — every morning)
Personalized Referral Emails (one per H1B job)
    ↓
Linked back to the Job Tracker → "Cover Letter" field
```

---

## Step 1: Define Your Role Categories

You should have already defined these in your `profile.md` under "Role Categories." Each category gets its own master blurb. Use 3-7 categories.

Example categories and their classification keywords:

| Bucket | Classification Keywords |
|---|---|
| Frontend Engineering | Frontend, Front-end, React, Vue, Angular, UI Engineer, Web Developer |
| Backend Engineering | Backend, Back-end, Server, API, Systems, Go, Java, Python Engineer |
| Full Stack | Full Stack, Fullstack, Software Engineer (general) |
| DevOps / Platform | DevOps, SRE, Site Reliability, Infrastructure, Platform, Cloud |
| ML / AI | Machine Learning, ML, AI, Data Science, Applied Scientist |

---

## Step 2: Write Your Initial Master Blurbs

For each category, write a master referral email that follows this exact structure. Use the placeholders `[Hiring Manager]`, `[Company]`, and `[Role Title]` — the automation fills these in later.

### Template Structure

```
Hi [Hiring Manager],

I'd like to introduce [Your Name] for the [Role Title] role at [Company].

[One anchor sentence: total years of experience, key companies, and the narrative thread that fits THIS category. Keep it to 1-2 sentences.]

A few highlights that map to what you're looking for:

- [Bullet 1: Your most relevant achievement for this category, with a quantified result]
- [Bullet 2: Another relevant achievement]
- [Bullet 3: Another relevant achievement]

[Closing paragraph: where you're based, 1-2 adjectives about working style, what you're looking for next — framed as a match for the company.]

[Your pronoun] resume is attached.

Best,
```

### Style Rules

- Written in **third person**, as if a friend is referring you (the referrer is the writer, not you)
- **Concise** — no more than 150-200 words total
- **No em-dashes** — use commas, periods, colons, semicolons, or parentheses instead
- **Qualitative or round numbers** — write like a friend would remember, not like a resume. "Ran a $24M budget" not "$23,847,291.00". "Reduced latency by about 40%" not "39.7%"
- **3 bullets** (4 max), each 1-2 lines
- **Don't invent facts** — only include real achievements from your resume
- End with "Her/His/Their resume is attached." then a blank line, then "Best,"

### Example Master Blurb (Backend Engineering)

```
Hi [Hiring Manager],

I'd like to introduce Alex Chen for the [Role Title] role at [Company].

Alex is a backend engineer with 6 years of experience across Google and Stripe,
focused on distributed systems, API design, and payment infrastructure.

A few highlights that map to what you're looking for:

- Built the real-time settlement engine at Stripe that processes around $2B in
  annual transaction volume, reducing reconciliation errors by 85%.
- Designed and shipped a rate-limiting service at Google that handles 200M daily
  requests with sub-millisecond p99 latency.
- Led a team of 4 engineers to migrate a monolithic payment service to
  microservices, cutting deploy times from 45 minutes to under 3 minutes.

Alex is based in San Francisco, is known for writing clean, well-tested code and
thinking carefully about system boundaries. He's looking for a senior backend
role at a company where infrastructure quality directly impacts the product.

His resume is attached.

Best,
```

---

## Step 3: Generate Your Initial Master Blurbs (Automated)

Instead of writing all blurbs by hand, you can have Claude generate them from your resume and profile. Paste this prompt into Claude Cowork:

```
I need you to generate my initial master referral blurbs. Here's what to do:

1. Read my profile at [PROFILE_PATH] to understand my target roles and role categories.
2. Read my resume at [RESUME_PATH] to get my actual experience and achievements.
3. For each role category in my profile, write a master referral blurb following this exact structure:

   - Third person, written as a friend referring me to a hiring manager
   - Use placeholders [Hiring Manager], [Company], [Role Title]
   - Structure:
     (1) Opening: "Hi [Hiring Manager], I'd like to introduce [YOUR_NAME] for the [Role Title] role at [Company]."
     (2) Anchor sentence: total years, key companies, the narrative thread for THIS category
     (3) "A few highlights that map to what you're looking for:"
     (4) Three bullets (four max), choosing resume wins most relevant to THIS category
     (5) Closing: location, working style, what I'm looking for next
     (6) "[Pronoun] resume is attached." then blank line then "Best,"
   - Style: concise, NO em-dashes, qualitative numbers, 3-4 bullets of 1-2 lines each, don't invent facts

4. Show me all the blurbs first so I can review and edit them before you save.

My role categories are:
- [CATEGORY_1]: keywords [KEYWORDS_1]
- [CATEGORY_2]: keywords [KEYWORDS_2]
- [CATEGORY_3]: keywords [KEYWORDS_3]
(add all your categories)
```

After Claude shows you the generated blurbs, review them and request any edits. Once you're happy, say:

```
These look good. Now save them to my Master Referral Blurbs database ([MASTER_BLURBS_DS]).
For each category, create or update a row with:
- Bucket = the category name
- Classification Keywords = the matching keywords
- Master Blurb = the blurb we just wrote
```

**Tip:** You can also do this iteratively — generate one blurb at a time, refine it, then move on to the next category.

### Manual Alternative

If you prefer to write blurbs yourself, populate each row in your Master Referral Blurbs database:
1. Set **Bucket** = your category name (e.g., "Backend Engineering")
2. Set **Classification Keywords** = the matching keywords (e.g., "Backend, Back-end, Server, API, Systems Engineer")
3. Set **Master Blurb** = your template email from Step 2

---

## Step 4: Set Up the Weekly Refresh (Automated)

The **Weekly Master Blurb Refresh** scheduled task (see `05 - Scheduled Task Prompts.md`, Task 6) runs every Sunday at 5 AM. It:

1. Reads your latest resume file
2. Regenerates all master blurbs from scratch, using fresh resume content
3. Updates each row in the Master Referral Blurbs database

This ensures your blurbs stay current as you update your resume.

**Resume location:** Store your resume in your Claude workspace folder (e.g., `/Documents/Claude/Job Search/resume.pdf` or a connected folder). Update the path in the scheduled task prompt.

---

## Step 5: Set Up the Daily Blurb Generator (Automated)

The **Daily H1B Referral Blurbs** scheduled task (see `05 - Scheduled Task Prompts.md`, Task 3) runs every day at 4 AM. It:

1. Loads all master blurbs from the database
2. Finds Job Tracker rows where H1B Sponsor = checked AND Cover Letter is empty
3. Classifies each job into the best-matching bucket
4. Fills in [Company] and [Role Title] placeholders
5. Optionally fetches the JD from the Job URL and tweaks one bullet to address a specific requirement
6. Saves the personalized blurb to the Referral Blurbs database
7. Links it back to the Job Tracker row's "Cover Letter" field

---

## How Jobs Are Classified Into Buckets

The daily task matches each job's Role (title) and other properties against each bucket's Classification Keywords. The matching logic:

1. Check the job title against each bucket's keywords
2. Pick the bucket with the strongest match
3. If ambiguous, use the job's other properties (Job Type, Notes) to disambiguate
4. If nothing clearly fits, use the closest bucket or a general-purpose one

---

## Customizing for Non-H1B Use

If you don't need H1B sponsorship but still want referral blurbs:
- Modify the Daily H1B Referral Blurbs task to generate blurbs for ALL jobs (not just H1B ones)
- Change the filter from "H1B Sponsor = checked AND Cover Letter is empty" to just "Cover Letter is empty AND Status = New"
- Skip the H1B-related databases and steps entirely

---

## Tips

- **Quality over quantity:** Spend time on your initial master blurbs. The weekly refresh preserves your structure and voice.
- **One blurb per category:** Don't try to create too many categories. 3-5 is usually enough.
- **Test with real jobs:** After setup, pick a job from your tracker and check that the personalized blurb reads naturally.
- **The referrer edits it:** These blurbs are drafts. The actual referrer should review and personalize further before sending.
