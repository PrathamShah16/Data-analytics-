# Demo Script — 5 to 7 Minute Presentation
## Quality Metric Dashboard — Theme B

**Total target time: 6:30**

Use this as a speaking outline. Rehearse once end-to-end before recording.

---

## 0. Before You Start (setup)
- [ ] Connect to Hofstra VPN via Tunnelblick (green icon)
- [ ] Run `~/Desktop/HofstraCS/HIT215/project1/run.sh`
- [ ] Browser opens automatically at http://127.0.0.1:8050
- [ ] Confirm all 5 KPI cards render and data loads
- [ ] Open Workbench side-by-side for the SQL walkthrough
- [ ] Start screen recording

---

## 1. Audience Framing — 45 seconds

> *"Hi, I'm Pratham, with Sowjanya and Hiren. Our project is a Quality Metric Dashboard for a Chief Medical Officer at a hospital — Theme B. The CMO's core problem is that they're accountable for hospital-wide quality, but they can't personally review every chart. They need a single-pane-of-glass view that surfaces whether any metric has crossed a benchmark threshold, who is affected, and how trends look over time. Our dashboard is built to answer those three questions in under 10 seconds."*

---

## 2. Dashboard Walkthrough — 2 minutes

### KPI Cards (30 seconds)
> *"Up top, five KPI cards. Each one is color-coded against a cited national benchmark. Green means we're inside the safe band, yellow means watch, red means intervene. Our hospital is green on readmissions — 2.6% female 7-day, 2.2% ICU 48-hour — both well below CMS thresholds. But it's red on in-hospital mortality at 9.9%, and red on elderly mortality at 14%. I'll come back to why those reds are not what they look like."*

### Time-Series Chart (30 seconds)
> *"The left chart is a dual-axis line showing monthly readmission trends — female 7-day on the left axis in orange, ICU 48-hour on the right axis in blue. You can see the MIMIC dates are shifted to the 2100–2200 range because that's how MIMIC de-identifies. The CMO would use this to spot a sustained upward trend over any 3-month window."*

### Mortality by Admission Type (30 seconds)
> *"The right chart — this is the one I'd put in a board deck. It breaks the 9.9% headline mortality rate down by admission type. Emergency is 12.9%, Urgent 12.1%, Elective only 2.6%, Newborn 0.8%. The story this tells is: **the hospital's mortality isn't high because of quality problems — it's high because we accept the sickest patients.** That's a completely different conversation than what the headline number suggests."*

### Gender Filter + Patient Drilldown (30 seconds)
> *"Below, a filterable, sortable patient drilldown table with pagination. I can filter by gender — female only, male only, or all — and the table refreshes live. Patients who expired during their admission are highlighted in red. This is the drilldown the CMO would use when the Quality Department asks 'who are these 41 elderly deaths?'"*

---

## 3. One Drilldown — 45 seconds

> *"Let me show you one drilldown. I'll filter to Female."*

→ *Click Female radio button → table updates*

> *"Now I can see only female patients. Subject 4, age 47, had one emergency admission, discharged alive. Subject 9 — this row is highlighted red — expired. Subject 20, age 75, elective admission, discharged alive. In a production version we'd add a diagnosis column and a link through to the underlying MIMIC-III `hadm_id`, but the pattern is there."*

---

## 4. SQL Logic Explanation — 1 minute

→ *Switch to Workbench*

> *"Every number you just saw is computed by one stored procedure — `refresh_all_kpis` — running against the live Hofstra MIMIC-III schema. Let me show the in-hospital mortality computation, because it's the simplest."*

→ *Open Workbench, run:*
```sql
SELECT
    ROUND(SUM(hospital_expire_flag) * 100.0 / COUNT(*), 4) AS mortality_pct
FROM hu_mimiciii_db.admissions;
```

> *"9.9261%. That matches the dashboard. The stored procedure wraps all five KPIs in one transaction, so either every metric updates or none does. Clicking 'Refresh KPIs' on the dashboard triggers a POST to Flask, which calls this procedure, which repopulates the summary table, which the dashboard reads. End-to-end in about three seconds."*

---

## 5. Benchmark Appropriateness — 45 seconds

> *"A word on thresholds. Our 9.9% mortality is RED against the AHRQ national band of 3–5%. That band is for general acute-care hospitals. MIMIC-III is data from Beth Israel Deaconess — a tertiary academic medical center with a large ICU. Its case mix is far sicker than the AHRQ average. So in a real board meeting, the CMO would footnote this number and show the admission-type breakdown I just demoed. That's exactly why the chart is there."*

> *"For readmissions, we chose a 7-day window instead of the CMS 30-day standard. That's a deliberate choice — 7 days catches the most preventable bouncebacks, before a patient makes it to their first follow-up visit. We cite CMS HRRP as the framework, but we're reporting a tighter custom measure."*

---

## 6. Limitations & Next Steps — 45 seconds

> *"Three limitations we'd flag to the CMO. One, MIMIC demo has 100 patients — not enough for statistical confidence, and the time-series is choppy. Two, our Patient Satisfaction KPI is synthetic and clearly labelled as such — MIMIC has no HCAHPS data. Three, none of these numbers are case-mix adjusted, which is why I keep hedging on the mortality interpretation."*

> *"Three next steps. Add a risk-adjusted mortality variant using comorbidity scoring. Add a 30-day readmission alongside our 7-day so we can benchmark against CMS directly. And replace the synthetic HCAHPS with real survey data once available. Thank you — happy to take questions."*

---

## Total: ~6:30

## Post-demo checklist
- [ ] Stop screen recording
- [ ] Trim the recording to the 5–7 minute range
- [ ] Save as `HIT215_Demo_Pratham_Sowjanya_Hiren.mp4`
- [ ] Upload to Canvas / shared drive per Dr. Lindo's instructions

---

## Pro tips

- **Talk to the dashboard, not to the camera.** Your cursor should be moving while you talk.
- **Pause at the KPI cards for one beat.** Let the colors land visually.
- **Don't apologize for the choppy time-series.** Frame it proactively as a demo-dataset limitation, which you already do.
- **The admission-type breakdown is your strongest moment** — lean into it.
- **End with a question or next step, not "thanks that's it."** You already do this.
