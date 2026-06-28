# Job Search Profile Template

Copy this template, fill in every section, and save it as `profile.md` in your Claude workspace folder (e.g., `/Documents/Claude/Job Search/profile.md`). The automation reads this file on every run.

---

```markdown
# My Profile — [Your Name]

## Summary
[One paragraph: years of experience, key companies you've worked at, core competencies, what sets you apart. This is the "elevator pitch" version of your background.]

Example: "Full-stack software engineer with 6 years of experience at Google and Stripe, specializing in distributed systems, API design, and developer tools. Built payment processing infrastructure handling $2B+ annual volume, led a team of 4 engineers, and shipped 3 major platform features used by 10K+ developers."


## Strengths — What Makes Me Stand Out

### Specific Wins
[List 5-10 concrete, quantified achievements. These feed into the scoring rubric and referral blurbs.]

- [Achievement with metric, e.g., "Reduced API latency by 40% across 200M daily requests"]
- [Achievement with metric]
- [Achievement with metric]
- ...

### Skills and Tools
[Group by category. These are matched against job descriptions during scoring.]

- **[Category 1, e.g., Languages]:** [e.g., Python, Go, TypeScript, Java]
- **[Category 2, e.g., Infrastructure]:** [e.g., AWS, Kubernetes, Terraform, Docker]
- **[Category 3, e.g., Databases]:** [e.g., PostgreSQL, Redis, DynamoDB, Elasticsearch]
- **[Category 4, e.g., Practices]:** [e.g., CI/CD, system design, A/B testing, observability]
- ...


## Target Roles
[List the exact job titles you're searching for. Be specific — these drive Indeed searches and title matching.]

- [e.g., Software Engineer]
- [e.g., Senior Software Engineer]
- [e.g., Backend Engineer]
- [e.g., Full Stack Engineer]
- [e.g., Staff Engineer]


## Role Categories
[Group your target roles into 3-7 buckets. These become your Job Type categories in the tracker AND your referral blurb buckets. List them in priority order — when a job matches multiple categories, the first match wins.]

1. **[Category 1 name]** — [matching keywords/titles, e.g., "Backend", "Server", "API Engineer", "Systems Engineer"]
2. **[Category 2 name]** — [matching keywords/titles]
3. **[Category 3 name]** — [matching keywords/titles]
4. **[Category 4 name]** — [matching keywords/titles]
5. **[Catch-all category]** — everything else that's still relevant
6. **Others** — anything that doesn't fit above

Example for a marketing professional:
1. **Product Marketing** — "Product Marketing", "PMM", "GTM"
2. **Growth/Performance** — "Growth Marketing", "Performance Marketing", "Demand Gen"
3. **Brand/Content** — "Brand Marketing", "Content Marketing", "Communications"
4. **Lifecycle/CRM** — "Lifecycle", "CRM", "Email Marketing", "Retention"
5. **General Marketing** — "Marketing Manager", "Senior Marketing Manager"
6. **Others** — anything non-marketing

Example for a software engineer:
1. **Backend** — "Backend", "Back-end", "Server", "API Engineer"
2. **Frontend** — "Frontend", "Front-end", "React", "UI Engineer"
3. **Full Stack** — "Full Stack", "Fullstack", "Software Engineer" (general)
4. **DevOps/Platform** — "DevOps", "SRE", "Infrastructure", "Platform"
5. **ML/AI** — "Machine Learning", "ML Engineer", "AI Engineer"
6. **Others** — anything else


## Seniority
[Define the level range you want.]

**Include:** [e.g., Mid-level, Senior, Staff, Manager, Lead]
**Skip:** [e.g., Intern, Junior, Associate, Coordinator, Director, VP, Head of, C-level]


## Target Companies

### High-likelihood (score 3)
[Companies where you have a strong shot — alumni network, referrals, exact skill match, or they're actively hiring your role.]

- [Company 1]
- [Company 2]
- ...

### Medium-likelihood (score 2)
[Good companies that fit your background but no special advantage.]

- [Company 1]
- [Company 2]
- ...

### Companies to Skip (score 0)
[Companies you've already rejected, had bad experiences with, or aren't interested in.]

- [Company 1]
- [Company 2]
- ...


## Location Preferences

### Tier 1 — Preferred (score 1.0)
[Your top locations. Include "Remote" if you want remote roles.]

- Remote (US)
- [City 1, e.g., San Francisco, CA]
- [City 2, e.g., New York, NY]

### Tier 2 — Acceptable (score 0.7)
- [City, e.g., Seattle, WA]
- [City, e.g., Austin, TX]
- ...

### Tier 3 — If the role is great (score 0.5)
- [City]
- ...

### Region Labels
[Map your cities to the Region select options used in the tracker:]
- Remote-US
- NYC
- SF Bay Area
- LA
- Austin
- Chicago
- Boston
- Seattle
- Other US
[Add or remove regions as needed.]


## Compensation
[Your target range. Used for context, not hard filtering.]

- Base salary target: $[X]K — $[Y]K
- Total comp target: $[X]K — $[Y]K (if equity/bonus matters)


## Visa / Work Authorization
[Delete this section if not applicable.]

- Status: [e.g., Need H1B sponsorship / OPT / CPT / US Citizen / Green Card]
- Preference: Prioritize companies that sponsor H1B visas
- The system will cross-reference against the H1B Sponsors database


## Industries of Interest
[Optional — helps with scoring and filtering.]

- [e.g., Fintech, Developer Tools, E-commerce, Healthcare, AI/ML]

## Industries to Avoid
- [e.g., Defense, Gambling, Tobacco]
```

---

## How This File Is Used

- **Step 0 of every Daily Job Scout run:** Claude reads this file and holds it in context for all scoring decisions
- **Title match scoring:** Compares job titles against your Target Roles list
- **Company match scoring:** Checks companies against your High/Medium/Skip tiers
- **Skills overlap scoring:** Matches JD requirements against your Skills and Tools
- **Location scoring:** Uses your Tier 1/2/3 preferences
- **Role function scoring:** Matches the role's function against your Role Categories
- **Seniority filtering:** Skips titles containing your excluded levels
- **Referral blurb generation:** Uses your Strengths and Wins to write personalized emails
