import requests
import os

APP_ID  = os.environ.get("ADZUNA_APP_ID")
APP_KEY = os.environ.get("ADZUNA_APP_KEY")

def fetch_jobs(query, country="gb", num_results=5):
    url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"
    params = {
        "app_id": APP_ID,
        "app_key": APP_KEY,
        "results_per_page": num_results,
        "what": query,
        "content-type": "application/json"
    }
    response = requests.get(url, params=params)
    jobs = response.json().get("results", [])

    results = []
    for job in jobs:
        results.append({
            "title":       job.get("title", ""),
            "company":     job.get("company", {}).get("display_name", ""),
            "location":    job.get("location", {}).get("display_name", ""),
            "description": job.get("description", "")[:300],
            "url":         job.get("redirect_url", "")
        })
    return results

# Test it
jobs = fetch_jobs("HR transformation manager", country="gb", num_results=3)
for job in jobs:
    print(f"Title:    {job['title']}")
    print(f"Company:  {job['company']}")
    print(f"Location: {job['location']}")
    print(f"URL:      {job['url']}")
    print("---")