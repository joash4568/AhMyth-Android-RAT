"""
PERSONAL CONFIGURATION - User must fill these details
Use environment variables where possible.
"""
import os

# Personal Information
FULL_NAME = os.getenv("LI_FULL_NAME", "Your Full Name")
EMAIL = os.getenv("LI_EMAIL", "your.email@domain.com")
PHONE = os.getenv("LI_PHONE", "+1234567890")
LINKEDIN_PASSWORD = os.getenv("LI_PASSWORD", "your_linkedin_password")

# Professional Details
CURRENT_TITLE = os.getenv("LI_TITLE", "AI Trainer & Content Writer")
YEARS_EXPERIENCE = os.getenv("LI_YEARS", "3")
KEY_SKILLS = [
    s.strip() for s in os.getenv(
        "LI_KEY_SKILLS",
        "AI Training, Content Writing, Machine Learning, Natural Language Processing"
    ).split(",")
]

# Resume versions (update paths as needed)
RESUME_VERSIONS = {
    'ai_training': 'templates/resumes/resume_ai.pdf',
    'content_writing': 'templates/resumes/resume_writing.pdf',
    'technical': 'templates/resumes/resume_technical.pdf'
}

# Application Preferences
MAX_APPLICATIONS_PER_DAY = int(os.getenv("LI_MAX_APPS", "25"))
PREFERRED_LOCATIONS = [
    s.strip() for s in os.getenv("LI_LOCATIONS", "Remote, Work from Home").split(",")
]
MIN_SALARY_EXPECTATION = int(os.getenv("LI_MIN_SALARY", "45000"))
