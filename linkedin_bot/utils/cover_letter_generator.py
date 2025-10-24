"""
INTELLIGENT COVER LETTER AND RESUME MANAGEMENT
"""
from __future__ import annotations
import os
import re
from typing import Dict, List
from datetime import datetime
from config import personal_data


class CoverLetterEngine:
    def __init__(self):
        self.templates_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates", "cover_letters")
        self.resumes_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates", "resumes")

    def load_template(self, job_type: str) -> str:
        """Load appropriate cover letter template based on job category"""
        templates = {
            'ai_training': 'ai_training.txt',
            'content_writing': 'content_writing.txt',
            'general': 'general.txt'
        }
        template_file = templates.get(job_type, 'general.txt')
        template_path = os.path.join(self.templates_path, template_file)
        with open(template_path, 'r', encoding='utf-8') as file:
            return file.read()

    def generate_cover_letter(self, job_data: Dict[str, str], job_type: str = 'general') -> str:
        """Generate personalized cover letter for specific job"""
        template = self.load_template(job_type)

        placeholders = {
            '{company_name}': job_data.get('company', 'the company'),
            '{job_title}': job_data.get('title', 'the position'),
            '{today_date}': datetime.now().strftime("%B %d, %Y"),
            '{full_name}': personal_data.FULL_NAME,
            '{email}': personal_data.EMAIL,
            '{phone}': personal_data.PHONE,
            '{custom_skills}': self.extract_relevant_skills(job_data),
            '{personalized_opening}': self.generate_opening_sentence(job_data)
        }

        cover_letter = template
        for placeholder, value in placeholders.items():
            cover_letter = cover_letter.replace(placeholder, value)

        return cover_letter

    def select_resume(self, job_data: Dict[str, str]) -> str:
        """Intelligently select the most appropriate resume version"""
        job_title = job_data.get('title', '').lower()

        if any(keyword in job_title for keyword in ['ai', 'machine learning', 'training', 'data']):
            return os.path.join(self.resumes_path, 'resume_ai.pdf')
        if any(keyword in job_title for keyword in ['writer', 'content', 'editor', 'copy']):
            return os.path.join(self.resumes_path, 'resume_writing.pdf')
        return os.path.join(self.resumes_path, 'resume_technical.pdf')

    def extract_relevant_skills(self, job_data: Dict[str, str]) -> str:
        """Extract and match skills from job description (heuristic)"""
        description = (job_data.get('description') or '') + ' ' + (job_data.get('title') or '')
        description_lower = description.lower()

        matched: List[str] = []
        for skill in personal_data.KEY_SKILLS:
            normalized = skill.strip()
            if not normalized:
                continue
            # simple word-boundary match to avoid partials
            pattern = r"\b" + re.escape(normalized.lower()) + r"\b"
            if re.search(pattern, description_lower):
                matched.append(normalized)
        # Fallback: top 3 skills
        if not matched:
            matched = personal_data.KEY_SKILLS[:3]
        return ', '.join(matched)

    def generate_opening_sentence(self, job_data: Dict[str, str]) -> str:
        """Generate compelling opening sentence based on job requirements (heuristic)"""
        company = job_data.get('company', '').strip() or 'your team'
        title = job_data.get('title', '').strip() or 'this role'
        if any(keyword in title.lower() for keyword in ['ai', 'machine', 'ml', 'data']):
            return f"As an experienced practitioner in AI and data, I am excited to contribute to {company} as a {title}."
        if any(keyword in title.lower() for keyword in ['writer', 'content', 'editor', 'copy']):
            return f"With a strong track record in content creation, I am eager to bring my writing expertise to {company} for the {title} position."
        return f"I am enthusiastic about the opportunity to contribute to {company} in the {title} role."
