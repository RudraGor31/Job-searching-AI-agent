import streamlit as st
import time
from utils import extract_text_from_pdf, send_email
from agents import (
    parse_resume_with_gemini, 
    simulate_job_discovery, 
    generate_cover_letter, 
    generate_interview_questions
)

# Page configuration
st.set_page_config(page_title="Agentic AI Job Application Ecosystem", page_icon="🌊", layout="wide")

# Load external CSS
def load_css(file_name):
    try:
        with open(file_name) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except Exception as e:
        pass

load_css("style.css")

# Session State Initialization
if "logs" not in st.session_state:
    st.session_state.logs = []
if "metrics" not in st.session_state:
    st.session_state.metrics = {"jobs_identified": 0, "successful_dispatches": 0, "fallbacks": 0}
if "resume_data" not in st.session_state:
    st.session_state.resume_data = None
if "jobs_list" not in st.session_state:
    st.session_state.jobs_list = []
if "pdf_bytes" not in st.session_state:
    st.session_state.pdf_bytes = None
if "pdf_name" not in st.session_state:
    st.session_state.pdf_name = None

def add_log(message: str):
    st.session_state.logs.append(f"> {time.strftime('%H:%M:%S')} - {message}")

# Sidebar Configuration (Secret-First Approach)
with st.sidebar:
    st.header("🔐 Security & Configuration")
    
    # Gemini API Key
    try:
        api_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        api_key = ""
        
    if not api_key:
        api_key = st.text_input("Gemini API Key", type="password")
    
    # SMTP Settings
    st.subheader("SMTP Transport")
    smtp_email = st.text_input("Sender Email", value="gorrudra3105@gmail.com")
    try:
        smtp_pass = st.secrets.get("SMTP_PASSWORD", "")
    except Exception:
        smtp_pass = ""
        
    if not smtp_pass:
        smtp_pass = st.text_input("App Password", type="password")
        
    st.subheader("Manual Overrides")
    manual_role_input = st.text_input("Prioritize Role (Optional)", help="Overrides AI-extracted role.")
    location_pref = st.text_input("Preferred Location", value="Remote")
    
# Main App Header
st.markdown("""
<div class="tops-header">
    <h1 class="tops-logo-text">TOPS Technologies</h1>
    <p style="color: #0288d1; font-weight: bold; font-size: 1.2rem;">Agentic AI Job Application Ecosystem</p>
</div>
""", unsafe_allow_html=True)

# Live Analytics Suite
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown('<div class="glass-container">', unsafe_allow_html=True)
    st.metric("Jobs Identified", st.session_state.metrics["jobs_identified"])
    st.markdown('</div>', unsafe_allow_html=True)
with col2:
    st.markdown('<div class="glass-container">', unsafe_allow_html=True)
    st.metric("Successful Dispatches", st.session_state.metrics["successful_dispatches"])
    st.markdown('</div>', unsafe_allow_html=True)
with col3:
    st.markdown('<div class="glass-container">', unsafe_allow_html=True)
    st.metric("API Fallbacks/Skips", st.session_state.metrics["fallbacks"])
    st.markdown('</div>', unsafe_allow_html=True)

st.divider()

# Core Content Area
main_col, log_col = st.columns([2, 1])

with main_col:
    st.markdown("### Step 1: Intelligent Resume Parsing")
    uploaded_file = st.file_uploader("Upload Resume (PDF)", type="pdf")
    
    if st.button("Initialize Agentic Workflow", use_container_width=True):
        if not api_key:
            st.error("Please provide a Gemini API Key in the sidebar.")
            st.stop()
        if not uploaded_file:
            st.error("Please upload a resume to proceed.")
            st.stop()
            
        st.session_state.pdf_bytes = uploaded_file.getvalue()
        st.session_state.pdf_name = uploaded_file.name
        
        with st.status("Agent processing...", expanded=True) as status:
            # Step 1: Parsing
            st.write("Extracting text from PDF...")
            resume_text = extract_text_from_pdf(uploaded_file)
            
            st.write("Analyzing candidate profile via Gemini...")
            resume_data = parse_resume_with_gemini(resume_text, api_key)
            
            # Override Logic
            if manual_role_input:
                resume_data["role"] = manual_role_input
                add_log(f"Role overridden manually to: {manual_role_input}")
                
            st.session_state.resume_data = resume_data
            add_log(f"Parsed Resume: {resume_data.get('role')} | {resume_data.get('experience_level')}")
            
            # Step 2: Simulated Discovery
            st.write("Simulating job discovery...")
            jobs = simulate_job_discovery(resume_data.get('role', 'Professional'), location_pref, api_key)
            st.session_state.jobs_list = jobs
            st.session_state.metrics["jobs_identified"] = len(jobs)
            add_log(f"Identified {len(jobs)} potential opportunities.")
            
            status.update(label="Initial processing complete!", state="complete", expanded=False)
            st.rerun()

    # If data is present, show steps 3 and 4
    if st.session_state.jobs_list:
        st.markdown("### Step 3 & 4: Dispatch Loop & Value Add")
        st.write(f"**Identified Role:** {st.session_state.resume_data.get('role')}")
        
        if st.button("Commence Dispatch Loop", use_container_width=True):
            if not smtp_pass:
                st.error("SMTP App Password is required for the dispatch loop.")
                st.stop()
                
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            jobs = st.session_state.jobs_list
            total_jobs = len(jobs)
            
            for i, job in enumerate(jobs):
                company = job.get('company', 'Unknown')
                job_role = job.get('role', 'Role')
                
                status_text.text(f"Processing application {i+1}/{total_jobs} for {company}...")
                add_log(f"Generating cover letter for {company} ({job_role})")
                
                # Generate Cover Letter
                cover_letter = generate_cover_letter(st.session_state.resume_data, job, api_key)
                
                # Send Email
                add_log(f"Dispatching email to {company} proxy...")
                subject = f"Application for {job_role} - {st.session_state.resume_data.get('role')}"
                
                email_result = send_email(
                    to_email=smtp_email, # Simulating dispatch by sending back to user
                    subject=subject, 
                    body=cover_letter, 
                    pdf_file_bytes=st.session_state.pdf_bytes, 
                    pdf_name=st.session_state.pdf_name, 
                    smtp_user=smtp_email, 
                    smtp_pass=smtp_pass
                )
                
                if email_result["success"]:
                    st.session_state.metrics["successful_dispatches"] += 1
                    add_log(f"✅ Success: Application dispatched to {company}.")
                elif email_result["error"] == "SMTPAuthenticationError":
                    st.session_state.metrics["fallbacks"] += 1
                    add_log(f"❌ Auth Error: Check App Password.")
                    st.toast("User Action Required: SMTP Authentication Failed!", icon="🚨")
                    st.stop()
                else:
                    st.session_state.metrics["fallbacks"] += 1
                    add_log(f"⚠️ Transport warning for {company}: {email_result['message']}")
                
                progress_bar.progress((i + 1) / total_jobs)
                
                # Rate Limiting (20s human mimicry as requested)
                if i < total_jobs - 1:
                    add_log("Entering human-mimicry sleep cycle (20s)...")
                    for sec in range(20, 0, -1):
                        status_text.text(f"Sleeping... {sec}s remaining before next dispatch.")
                        time.sleep(1)
            
            status_text.text("Dispatch loop complete!")
            
            # Step 4: Post-Process Value
            add_log("Generating interview preparation questions...")
            with st.spinner("Generating interview prep..."):
                questions = generate_interview_questions(st.session_state.resume_data.get('role'), api_key)
                
            st.success("Workflow Complete!")
            with st.expander("📝 View Interview Prep Questions", expanded=True):
                for q in questions:
                    st.write(f"- {q}")
                    
with log_col:
    st.markdown("### Execution Logs")
    
    logs_html = "".join([f"<p>{log}</p>" for log in st.session_state.logs])
    
    # CSS snippet directly for the autoscroll fallback since pure CSS scroll to bottom requires JS
    st.markdown(f"""
    <div class="terminal-log" id="terminal-log-container">
        {logs_html if logs_html else "<p>Awaiting agent initialization...</p>"}
    </div>
    <script>
        var terminal = document.getElementById("terminal-log-container");
        if(terminal) {{
            terminal.scrollTop = terminal.scrollHeight;
        }}
    </script>
    """, unsafe_allow_html=True)
