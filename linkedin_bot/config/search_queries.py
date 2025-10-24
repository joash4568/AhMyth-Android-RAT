"""
JOB SEARCH QUERIES - Customize based on target roles
"""

SEARCH_QUERIES = [
    {
        'keywords': 'AI Training Remote',
        'filters': {
            'location': 'Remote',
            'experience_level': ['1', '2', '3'],  # Entry, Associate, Mid-Senior
            'job_type': 'F',
            'easy_apply': True
        }
    },
    {
        'keywords': 'Content Writer Work From Home',
        'filters': {
            'location': 'Remote',
            'experience_level': ['1', '2', '3'],
            'job_type': 'F',
            'easy_apply': True
        }
    },
    {
        'keywords': 'AI Content Trainer Remote',
        'filters': {
            'location': 'Remote',
            'experience_level': ['1', '2', '3'],
            'job_type': 'F',
            'easy_apply': True
        }
    }
]

# Job blacklist - companies to avoid
BLACKLISTED_COMPANIES = [
    "example-company-1",
    "example-company-2"
]
