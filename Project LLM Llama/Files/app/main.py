import streamlit as st
import requests
from bs4 import BeautifulSoup
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root FIRST before any other imports
project_root = Path(__file__).parent.parent.parent
env_file = project_root / '.env'
load_dotenv(str(env_file))

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from chains import Chain
from portfolio import Portfolio

def scrape_website(url):
    """Scrape website content from URL."""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        # Remove script and style elements
        for script in soup(['script', 'style']):
            script.decompose()
        text = soup.get_text()
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        return text
    except Exception as e:
        return None

# Initialize Streamlit app
st.set_page_config(page_title="Cold Mail Generator", layout="wide")
st.title("📧 Cold Mail Generator")
st.markdown("Generate personalized cold emails based on job postings")

# Initialize session state
if 'chain' not in st.session_state:
    st.session_state.chain = Chain()
if 'portfolio' not in st.session_state:
    st.session_state.portfolio = Portfolio()
    st.session_state.portfolio.load_portfolio()
if 'generated_emails' not in st.session_state:
    st.session_state.generated_emails = {}
if 'last_url' not in st.session_state:
    st.session_state.last_url = None
if 'last_jobs' not in st.session_state:
    st.session_state.last_jobs = []

# Sidebar for configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    st.info("Enter a URL to a job posting page and generate a cold email")

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    url_input = st.text_input(
        "Enter a URL:",
        value="https://jobs.micro1.ai/post/ff15df4a-ae31-4fe9-9465-15459efea2b7?utm_source=AIjobs&utm_medium=job-board",
        placeholder="Paste a job posting URL here..."
    )

with col2:
    submit_button = st.button("🚀 Generate Email", type="primary", use_container_width=True)

# Process URL and generate email
if submit_button:
    if not url_input.strip():
        st.error("Please enter a valid URL")
    else:
        with st.spinner("🔄 Scraping website..."):
            scraped_text = scrape_website(url_input)
        
        if scraped_text is None:
            st.error("Failed to scrape the website. Please check the URL and try again.")
        else:
            with st.spinner("🤖 Extracting job details..."):
                try:
                    jobs = st.session_state.chain.extract_jobs(scraped_text)
                    st.session_state.last_url = url_input
                    st.session_state.last_jobs = jobs
                except Exception as e:
                    st.error(f"Error extracting jobs: {str(e)}")
                    jobs = []

# Display jobs if they exist in session state
if st.session_state.last_jobs:
    jobs = st.session_state.last_jobs
    st.success(f"✅ Found {len(jobs)} job(s)")
    
    for idx, job in enumerate(jobs, 1):
        job_key = f"job_{idx}"
        with st.expander(f"📋 Job {idx}: {job.get('role', 'Unknown Role')}", expanded=(idx == 1)):
            st.write(f"**Role:** {job.get('role', 'N/A')}")
            st.write(f"**Experience:** {job.get('experience', 'N/A')}")
            st.write(f"**Skills:** {job.get('skills', 'N/A')}")
            st.write(f"**Description:** {job.get('description', 'N/A')}")
            
            col_gen, col_space = st.columns([1, 3])
            
            with col_gen:
                if st.button(f"✉️ Generate Email", key=f"btn_{idx}"):
                    with st.spinner(f"📝 Generating email..."):
                        try:
                            # Extract skills to find relevant portfolio links
                            skills = job.get('skills', '')
                            # Convert skills list to string if needed
                            if isinstance(skills, list):
                                skills = ' '.join(skills)
                            portfolio_results = st.session_state.portfolio.query_links([skills])
                            
                            # Format links for email
                            links = []
                            if portfolio_results:
                                for result in portfolio_results:
                                    if isinstance(result, list):
                                        for metadata in result:
                                            if isinstance(metadata, dict) and 'links' in metadata:
                                                links.append(metadata['links'])
                            
                            email = st.session_state.chain.write_mail(job, links)
                            st.session_state.generated_emails[job_key] = email
                        except Exception as e:
                            st.error(f"Error generating email: {str(e)}")
            
            # Display generated email if it exists
            if job_key in st.session_state.generated_emails:
                st.success("✅ Email Generated!")
                st.markdown("---")
                st.markdown("### 📧 Generated Email:")
                email_text = st.session_state.generated_emails[job_key]
                st.text_area("Email Content:", value=email_text, height=300, disabled=True, key=f"email_display_{idx}")
                
                # Download button
                st.download_button(
                    label="📥 Download Email",
                    data=email_text,
                    file_name=f"email_job_{idx}.txt",
                    mime="text/plain",
                    key=f"download_{idx}"
                )
else:
    if submit_button:
        st.warning("⚠️ No jobs found in the scraped content. The page might not contain job postings.")