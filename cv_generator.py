import anthropic
import os
from docx import Document
from docx.shared import Pt

client = anthropic.Anthropic()

MY_CV = """
NAME: Darpan Kumar Jain
CONTACT: +39 344 409 8737 | Darpan.jain@gsom.polimi.it | Milan, Italy

SUMMARY:
MBA candidate at POLIMI GSoM specialising in AI & Digital Transformation,
with 6+ years partnering with senior leaders on workforce strategy and
organisational scaling for multinational clients across India, GCC, and Europe.

EXPERIENCE:
Skillventory Consultancy — Workforce Strategy & Transformation Lead (2019–2025)
- Senior HR partner to C-suite across 30+ organisations
- Full-cycle talent acquisition, HRBP advisory, workforce planning, people analytics
- Built Excel KPI dashboards tracking time-to-fill, attrition, pipeline conversion
- 30% reduction in time-to-hire, 20% reduction in attrition through data interventions
- Scaled one client from 50 to 150+ employees across 3 markets in 6 months
- Led team of 8

MBA PROJECT:
AI-Enabled Servitisation & Blue Ocean Strategy — Fava Storci (2025–26)
- Applied Blue Ocean Strategy Canvas + ERRC framework
- Built 36-month AI transformation roadmap for €100M manufacturer

EDUCATION:
- POLIMI GSoM — International MBA, AI & Digital Transformation (2025–2026)
- IIM Indore — Certificate in Business Analytics (2023)
- DAVV University — Bachelor of Commerce (2012–2015)

SKILLS:
- Strategy: transformation roadmaps, organisational design, workforce planning
- Analytics: Excel (advanced), Python, SQL, Tableau
- Languages: English (C1), Hindi (C2), Italian (B1)
"""

def generate_cv(job_title, company, job_description):
    print(f"  ✍  Writing tailored CV for {job_title} @ {company}...")

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        messages=[{
            "role": "user",
            "content": f"""
You are a CV writer. Rewrite the summary and reorder the bullet points 
in this CV to best match the job below. Keep all facts exactly the same — 
do NOT invent anything. Just reframe and reorder what's there.

JOB:
Title: {job_title}
Company: {company}
Description: {job_description[:500]}

MY CV:
{MY_CV}

Return only:
SUMMARY: <rewritten 3-line summary>
BULLETS:
- bullet 1
- bullet 2
- bullet 3
- bullet 4
- bullet 5
"""
        }]
    )

    tailored = response.content[0].text

    # Save as Word document
    doc = Document()

    # Name header
    name = doc.add_heading("Darpan Kumar Jain", 0)

    # Contact
    doc.add_paragraph("+39 344 409 8737  |  Darpan.jain@gsom.polimi.it  |  Milan, Italy")

    # Tailored summary + bullets from Claude
    doc.add_heading("Profile", level=1)
    doc.add_paragraph(tailored)

    # Education (fixed)
    doc.add_heading("Education", level=1)
    doc.add_paragraph("POLIMI GSoM — International MBA, AI & Digital Transformation (2025–2026)")
    doc.add_paragraph("IIM Indore — Certificate in Business Analytics (2023)")

    # Skills (fixed)
    doc.add_heading("Skills", level=1)
    doc.add_paragraph("Excel (advanced) · Python · SQL · Tableau · Workforce Planning · People Analytics")
    doc.add_paragraph("Languages: English (C1) · Hindi (C2) · Italian (B1)")

    # Save file
    filename = f"CV_{company}_{job_title}.docx".replace(" ", "_").replace("/", "-")
    doc.save(filename)
    print(f"  ✅ Saved: {filename}")
    return filename

# Test it
generate_cv(
    job_title="HR Analytics Manager",
    company="Siemens",
    job_description="We need an HR Analytics Manager to lead people data strategy, build dashboards, and partner with business leaders on workforce planning decisions."
)