"""
GLOBAL SETTINGS AND CONSTANTS
"""
import os

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
LOG_FILE = os.path.join(DATA_DIR, 'activity_log.txt')
APPLIED_JOBS_CSV = os.path.join(DATA_DIR, 'applied_jobs.csv')

# Automation Controls
HEADLESS = False  # Recommend False during setup/debug
MAX_RETRIES = 3
RATE_LIMIT_MIN_SEC = 3
RATE_LIMIT_MAX_SEC = 7
DAILY_APPLICATION_LIMIT = 25

# Safety and review options
REVIEW_BEFORE_SUBMIT = os.getenv('LI_REVIEW_MODE', 'false').lower() in ('1', 'true', 'yes')
REVIEW_WAIT_SECONDS = int(os.getenv('LI_REVIEW_WAIT', '20'))

# LinkedIn URLs
LINKEDIN_LOGIN_URL = 'https://www.linkedin.com/login'
LINKEDIN_JOBS_URL = 'https://www.linkedin.com/jobs/search/'

# Emergency
EMERGENCY_STOP_FILE = os.path.join(BASE_DIR, '.STOP')
