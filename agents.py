import google.generativeai as genai
import json

# Fallback templates for graceful degradation
FALLBACK_RESUME_DATA = {
    "role": "General Software Professional",
    "skills": ["Communication", "Problem Solving", "Adaptability"],
    "experience_level": "Mid-Level"
}

FALLBACK_JOBS = [
    {"company": "TechNova Solutions", "role": "Software Engineer", "location": "Remote"},
    {"company": "Apex Dynamics", "role": "Full-Stack Developer", "location": "Remote"},
    {"company": "Global Systems Inc.", "role": "Backend Engineer", "location": "Remote"}
]

def get_gemini_model(api_key: str):
    """Configures and returns the Gemini Flash model for speed and efficiency."""
    genai.configure(api_key=api_key)
    return genai.GenerativeModel('gemini-1.5-flash')

def parse_resume_with_gemini(resume_text: str, api_key: str) -> dict:
    """Intelligent parsing to extract applicant traits with a robust JSON fallback."""
    try:
        model = get_gemini_model(api_key)
        prompt = f"""
        Extract the applicant's primary role, core skills, and experience level from the following resume text.
        Respond strictly in valid JSON format matching this schema:
        {{
            "role": "string",
            "skills": ["string"],
            "experience_level": "string"
        }}
        
        Resume Text:
        {resume_text}
        """
        response = model.generate_content(prompt)
        text_resp = response.text.strip()
        
        # Strip markdown syntax if present
        if text_resp.startswith("```json"):
            text_resp = text_resp[7:-3].strip()
        elif text_resp.startswith("```"):
            text_resp = text_resp[3:-3].strip()
            
        return json.loads(text_resp)
        
    except Exception as e:
        # Graceful degradation on 429 Quota Exceeded or overall failure
        if "429" in str(e) or "Quota Exceeded" in str(e):
            print("Quota Exceeded - using fallback templates.")
        return FALLBACK_RESUME_DATA

def simulate_job_discovery(role: str, location: str, api_key: str) -> list:
    """Generates a list of mock opportunities for the applicant."""
    try:
        model = get_gemini_model(api_key)
        prompt = f"""
        Generate 3 realistic, mock job opportunities for a "{role}" looking for roles in "{location}".
        Respond strictly in valid JSON format as a list of objects matching this schema:
        [
            {{
                "company": "string",
                "role": "string",
                "location": "string"
            }}
        ]
        """
        response = model.generate_content(prompt)
        text_resp = response.text.strip()
        
        if text_resp.startswith("```json"):
            text_resp = text_resp[7:-3].strip()
        elif text_resp.startswith("```"):
            text_resp = text_resp[3:-3].strip()
            
        return json.loads(text_resp)
        
    except Exception as e:
        return FALLBACK_JOBS

def generate_cover_letter(candidate_data: dict, job_data: dict, api_key: str) -> str:
    """Generates a hyper-personalized cover letter matching the candidate's skills to the company."""
    try:
        model = get_gemini_model(api_key)
        skills_str = ", ".join(candidate_data.get('skills', []))
        
        prompt = f"""
        Write a professional, hyper-personalized cover letter for the following scenario:
        Candidate Role: {candidate_data.get('role')}
        Candidate Skills: {skills_str}
        Candidate Experience Level: {candidate_data.get('experience_level')}
        
        Applying to:
        Company: {job_data.get('company')}
        Job Role: {job_data.get('role')}
        
        The tone should be confident, concise, and focused on value delivery to {job_data.get('company')}.
        """
        response = model.generate_content(prompt)
        return response.text.strip()
        
    except Exception as e:
        # Template Engine Fallback
        return f"""Dear Hiring Manager at {job_data.get('company')},

I am thrilled to apply for the {job_data.get('role')} position. With my background as a {candidate_data.get('role')} and skills in {', '.join(candidate_data.get('skills', []))[:60]}, I am confident in my ability to deliver immediate value to your team.

Thank you for your time and consideration. I look forward to the possibility of discussing this exciting opportunity.

Best regards,
A passionate applicant"""

def generate_interview_questions(role: str, api_key: str) -> list:
    """Post-Process Value: Generate 10 tailored interview preparation questions."""
    try:
        model = get_gemini_model(api_key)
        prompt = f"""
        Generate 10 tailored, challenging interview preparation questions for a candidate applying for a "{role}" position.
        Return ONLY a JSON list of strings without any conversational filler. Example: ["Q1", "Q2", ...]
        """
        response = model.generate_content(prompt)
        text_resp = response.text.strip()
        
        if text_resp.startswith("```json"):
            text_resp = text_resp[7:-3].strip()
        elif text_resp.startswith("```"):
            text_resp = text_resp[3:-3].strip()
            
        questions = json.loads(text_resp)
        if isinstance(questions, list) and len(questions) > 0:
            return questions
        return [f"General question for {role}"] * 10
        
    except Exception as e:
        return [
            f"Can you describe your experience working as a {role}?",
            "What has been your most challenging project so far, and how did you navigate it?",
            "How do you handle conflict in a team setting?",
            "What are the top three skills that make you a great fit for this role?",
            "How do you keep up with the latest trends in your profession?",
            "Describe a time when you had to learn a new tool quickly.",
            "How do you prioritize your tasks when dealing with tight deadlines?",
            "Can you explain a complex concept to a non-technical stakeholder?",
            "What is your approach to giving and receiving feedback?",
            "Where do you see yourself professionally in the next three to five years?"
        ]
