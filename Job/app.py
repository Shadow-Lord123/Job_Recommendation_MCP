import streamlit as st
from src.helper import extract_text_from_pdf, ask_openai, fetch_linkedin_jobs, get_job_recommendations
import os

st.set_page_config(page_title="Job Recommender", layout="wide")
st.title("AI Job Recommender")
st.markdown("Upload your resume and get real job recommendations from LinkedIn based on your skills and experience.")

uploaded_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])

if uploaded_file:
    # Save uploaded file temporarily
    with open("temp_resume.pdf", "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    with st.spinner("Extracting text from your resume..."):
        resume_text = extract_text_from_pdf("temp_resume.pdf")
    
    if resume_text:
        # Display a preview of extracted text
        with st.expander("📄 View Extracted Resume Text"):
            st.text(resume_text[:500] + "..." if len(resume_text) > 500 else resume_text)
        
        with st.spinner("Analyzing your resume with AI..."):
            # Get comprehensive job recommendations
            recommendations = get_job_recommendations(resume_text)
        
        if recommendations:
            st.markdown("---")
            st.header("🎯 Your Job Recommendations")
            
            # Display recommendations in a nice format
            st.markdown(f"""
            <div style='background-color: #1e1e1e; padding: 20px; border-radius: 10px; color: white;'>
                {recommendations}
            </div>
            """, unsafe_allow_html=True)
            
            # Extract skills from the resume for job search
            with st.spinner("Finding real job listings on LinkedIn..."):
                # Get skills from resume
                skills_prompt = f"""
                Based on this resume, extract the top 5 technical skills. 
                Return only the skills separated by commas.
                Resume: {resume_text[:2000]}
                """
                skills_response = ask_openai(skills_prompt, max_tokens=100)
                
                if skills_response:
                    skills = [skill.strip() for skill in skills_response.replace('\n', ',').split(',') if skill.strip()]
                    
                    # Create tabs for different skills
                    st.subheader("🔍 Live Job Listings on LinkedIn")
                    
                    # Use top 3 skills for job search
                    search_skills = skills[:3]
                    
                    tabs = st.tabs([f"💼 {skill}" for skill in search_skills])
                    
                    for idx, tab in enumerate(tabs):
                        with tab:
                            skill = search_skills[idx]
                            with st.spinner(f"Searching LinkedIn for {skill} jobs..."):
                                jobs = fetch_linkedin_jobs(skill, rows=10)
                                
                                if jobs:
                                    for job in jobs[:10]:
                                        with st.container():
                                            st.markdown(f"**{job.get('title', 'N/A')}**")
                                            st.markdown(f"🏢 {job.get('company', 'N/A')}")
                                            st.markdown(f"📍 {job.get('location', 'N/A')}")
                                            if job.get('salary') and job.get('salary') != "Not specified":
                                                st.markdown(f"💰 {job.get('salary', 'N/A')}")
                                            if job.get('posted_date'):
                                                st.markdown(f"📅 Posted: {job.get('posted_date', 'N/A')}")
                                            if job.get('url') and job.get('url') != "#":
                                                st.markdown(f"[Apply Now]({job.get('url')})")
                                            st.markdown("---")
                                else:
                                    st.info(f"No jobs found for {skill}. Try a different skill.")
                else:
                    st.warning("Could not extract skills from your resume.")
        else:
            st.error("Could not generate recommendations. Please check your OpenAI API key.")
    else:
        st.error("Could not extract text from the PDF. Please ensure it's a valid PDF.")

# Clean up temporary file
if os.path.exists("temp_resume.pdf"):
    os.remove("temp_resume.pdf")

st.markdown("---")
st.markdown("💡 **Note:** Job listings are fetched from LinkedIn using Apify. Make sure you have a valid Apify API token.")