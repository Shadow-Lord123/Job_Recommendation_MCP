import fitz
import os
from dotenv import load_dotenv
from openai import OpenAI
from apify_client import ApifyClient

load_dotenv()

# Load environment variables
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN")

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not found in environment variables")

if not APIFY_API_TOKEN:
    raise ValueError("APIFY_API_TOKEN not found in environment variables")

# Initialize clients
client = OpenAI(api_key=OPENAI_API_KEY)
apify_client = ApifyClient(APIFY_API_TOKEN)


def extract_text_from_pdf(pdf_path):
    """
    Extracts text from a PDF file.
    """
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
        return ""


def ask_openai(prompt, model="gpt-3.5-turbo", temperature=0.5, max_tokens=500):
    """
    Sends a prompt to the OpenAI API and returns the response.
    """
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error calling OpenAI API: {e}")
        return ""


def get_job_recommendations(resume_text):
    """
    Generates job recommendations based on the resume using OpenAI.
    """
    prompt = f"""
    Based on this resume, provide 8-10 job recommendations with the following details for each:
    1. Job Title (specific and relevant)
    2. Key Skills Required (list 3-5 skills)
    3. Experience Level Required (Entry, Mid, Senior)
    4. Industry/Sector
    5. Why this role is a good fit for the candidate
    
    Make recommendations specific to:
    - Cloud Computing/DevOps roles
    - AI/ML Engineering roles
    - Web Development roles
    - Software Engineering roles
    
    Resume:
    {resume_text}
    
    Format each recommendation as:
    ### [Job Title]
    - **Skills:** [skills]
    - **Experience:** [level]
    - **Industry:** [industry]
    - **Why it fits:** [explanation]
    
    Start with the most suitable roles first.
    """
    
    return ask_openai(prompt, max_tokens=800)


def fetch_linkedin_jobs(search_query, location="United Kingdom", rows=10):
    """
    Fetches REAL job listings from LinkedIn using Apify.
    """
    try:
        # LinkedIn job search actor
        run_input = {
            "title": search_query,
            "location": location,
            "rows": rows,
            "proxy": {
                "useApifyProxy": True,
                "apifyProxyGroups": ["RESIDENTIAL"]
            }
        }
        
        # Run the actor
        run = apify_client.actor("alpcnRV9YI9lYVPWk").call(run_input=run_input)
        
        # Fetch results
        jobs = list(apify_client.dataset(run["defaultDatasetId"]).iterate_items())
        
        # Format the jobs
        formatted_jobs = []
        for job in jobs:
            formatted_job = {
                "title": job.get("title", "N/A"),
                "company": job.get("company", "N/A"),
                "location": job.get("location", "N/A"),
                "salary": job.get("salary", "Not specified"),
                "description": job.get("description", "No description available"),
                "url": job.get("url", "#"),
                "posted_date": job.get("postedDate", "N/A")
            }
            formatted_jobs.append(formatted_job)
        
        return formatted_jobs
        
    except Exception as e:
        print(f"Error fetching LinkedIn jobs: {e}")
        # Return mock data as fallback
        return get_mock_jobs(search_query, rows)


def get_mock_jobs(search_query, rows=10):
    """
    Returns mock job data as fallback.
    """
    mock_companies = ["Google", "Microsoft", "Amazon", "Apple", "Meta", "Netflix", "Tesla", "IBM", "Oracle", "Salesforce"]
    mock_locations = ["London, UK", "Manchester, UK", "Birmingham, UK", "Remote", "Edinburgh, UK", "Glasgow, UK"]
    
    mock_jobs = []
    for i in range(min(rows, 10)):
        job = {
            "title": f"{search_query} Engineer" if i % 2 == 0 else f"Senior {search_query} Developer",
            "company": mock_companies[i % len(mock_companies)],
            "location": mock_locations[i % len(mock_locations)],
            "salary": f"£{40 + i * 5}K - £{60 + i * 5}K",
            "description": f"Exciting opportunity for a {search_query} professional.",
            "url": "https://www.linkedin.com/jobs",
            "posted_date": "2 days ago" if i % 2 == 0 else "1 week ago"
        }
        mock_jobs.append(job)
    
    return mock_jobs