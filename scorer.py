import anthropic
import os

client = anthropic.Anthropic()

MY_PROFILE = """
- 6 years HR strategy, workforce planning, people analytics
- MBA at POLIMI Milan, specialising in AI & Digital Transformation
- Experience: C-suite advisory, 30+ multinational clients
- Skills: Excel, Python, SQL, Tableau, KPI dashboards
- Looking for: AI Product Manager intern OR HR mid-level roles
- No pure tech/software companies for AI PM roles
- English language roles only
"""

def score_job(job_title, company, description):
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=500,
        messages=[
            {
                "role": "user",
                "content": f"""
You are a job fit analyser. Score this job for my profile.

MY PROFILE:
{MY_PROFILE}

JOB:
Title: {job_title}
Company: {company}
Description: {description}

Give a score from 0-10 and one sentence explaining why.
Format your response exactly like this:
SCORE: X
REASON: your reason here
"""
            }
        ]
    )
    return response.content[0].text

# Test it with a fake job
result = score_job(
    job_title="AI Product Manager Intern",
    company="Siemens Healthineers",
    description="We are looking for an AI PM intern to help define product requirements for our AI diagnostic tools. You will work with clinical teams and engineers to translate business needs into product features. Background in business or healthcare preferred."
)

print(result)