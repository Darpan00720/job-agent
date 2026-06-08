import requests
import anthropic
import os
import csv
import webbrowser
from datetime import date
from cv_generator import generate_cv

client = anthropic.Anthropic()

APP_ID  = os.environ.get("ADZUNA_APP_ID")
APP_KEY = os.environ.get("ADZUNA_APP_KEY")

MY_PROFILE = """
- 6 years HR strategy, workforce planning, people analytics (Asia/GCC — no EU experience yet)
- MBA at POLIMI Milan, specialising in AI & Digital Transformation (graduating 2026)
- Experience: C-suite advisory, 30+ multinational clients
- Skills: Excel, Python, SQL, Tableau, KPI dashboards
- Looking for: AI Product Manager INTERN or HR mid-level roles only
- Will need visa sponsorship or role must be remote/open to non-EU nationals
- No pure tech/software companies for AI PM roles
- English language roles only
- SCORING RULES: penalise senior/director/VP roles heavily
- SCORING RULES: penalise roles requiring European experience
- SCORING RULES: reward intern, junior, associate, graduate level for AI PM
- SCORING RULES: reward mid-level analyst/manager for HR
"""

SEARCHES = [
    {"query": "HR transformation manager",      "country": "de"},
    {"query": "HR transformation manager",      "country": "nl"},
    {"query": "HR transformation manager",      "country": "at"},
    {"query": "people analytics manager",       "country": "de"},
    {"query": "people analytics manager",       "country": "nl"},
    {"query": "HR strategy manager",            "country": "de"},
    {"query": "HR business partner",            "country": "nl"},
    {"query": "workforce planning analyst",     "country": "de"},
    {"query": "AI product manager intern",      "country": "de"},
    {"query": "AI product manager intern",      "country": "nl"},
    {"query": "digital product manager intern", "country": "de"},
    {"query": "associate product manager",      "country": "nl"},
    {"query": "innovation intern",              "country": "de"},
    {"query": "AI product intern",              "country": "at"},
]

def fetch_jobs(query, country, num_results=5):
    url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"
    params = {
        "app_id": APP_ID,
        "app_key": APP_KEY,
        "results_per_page": num_results,
        "what": query,
        "content-type": "application/json"
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        return response.json().get("results", [])
    except:
        return []

def score_job(title, company, description):
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=200,
        messages=[{
            "role": "user",
            "content": f"""
Score this job for my profile from 0-10.

MY PROFILE:
{MY_PROFILE}

JOB:
Title: {title}
Company: {company}
Description: {description[:400]}

Reply in exactly this format:
SCORE: X
REASON: one sentence
"""
        }]
    )
    return response.content[0].text

def extract_score(result_text):
    try:
        line = [l for l in result_text.split("\n") if "SCORE:" in l][0]
        return int(line.replace("SCORE:", "").strip())
    except:
        return 0

def already_seen(url):
    try:
        with open("jobs.csv", "r") as f:
            return url in f.read()
    except:
        return False

# ── Main run ──────────────────────────────────────────────────────────────────
print("\n🌍 Starting EU job scan...\n")

all_jobs = []
seen_urls = set()

for search in SEARCHES:
    query   = search["query"]
    country = search["country"]
    print(f"  🔍 [{country.upper()}] {query}")
    jobs = fetch_jobs(query, country)
    for job in jobs:
        url = job.get("redirect_url", "")
        if url and url not in seen_urls and not already_seen(url):
            seen_urls.add(url)
            all_jobs.append(job)

print(f"\n📋 Found {len(all_jobs)} new jobs. Scoring...\n")

top_jobs = []

for job in all_jobs:
    title    = job.get("title", "")
    company  = job.get("company", {}).get("display_name", "")
    desc     = job.get("description", "")
    url      = job.get("redirect_url", "")
    location = job.get("location", {}).get("display_name", "")

    result = score_job(title, company, desc)
    score  = extract_score(result)

    print(f"  {'🟢' if score >= 8 else '🟡' if score >= 6 else '🔴'} [{score}/10] {title} @ {company} ({location})")

    # Add header if file is new
file_exists = os.path.exists("jobs.csv")
with open("jobs.csv", "a", newline="") as f:
    writer = csv.writer(f)
    if not file_exists:
        writer.writerow(["Company", "Position", "Job Link", "Score", "Comment"])
    writer.writerow([company, title, url, score, result])
    if score >= 8:
        top_jobs.append({
            "title": title, "company": company,
            "description": desc, "url": url,
            "score": score, "tier": "top"
        })
    elif score >= 6:
        top_jobs.append({
            "title": title, "company": company,
            "description": desc, "url": url,
            "score": score, "tier": "good"
        })

# ── Act on results ─────────────────────────────────────────────────────────────
if top_jobs:
    tier_top  = [j for j in top_jobs if j["tier"] == "top"]
    tier_good = [j for j in top_jobs if j["tier"] == "good"]

    if tier_top:
        print(f"\n🏆 {len(tier_top)} top jobs (8+) — generating CVs + opening browser...\n")
        for job in tier_top:
            generate_cv(job["title"], job["company"], job["description"])
            webbrowser.open(job["url"])

    if tier_good:
        print(f"\n👍 {len(tier_good)} good jobs (6-7) — generating CVs only...\n")
        for job in tier_good:
            generate_cv(job["title"], job["company"], job["description"])
else:
    print("\n  No jobs scored 6+ this run.")

print("\n✅ Done. Check jobs.csv for all results.\n")