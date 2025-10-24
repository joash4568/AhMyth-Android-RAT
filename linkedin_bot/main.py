"""
MAIN BOT CONTROLLER - Handles the primary workflow and coordination between modules
"""
from __future__ import annotations
import os
import time
import random
from datetime import datetime

import pandas as pd
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from utils.browser_manager import StealthBrowser
from utils.application_handler import ApplicationManager
from utils.cover_letter_generator import CoverLetterEngine
from utils.logger import logger
from config import settings, personal_data, search_queries


class LinkedInJobBot:
    def __init__(self):
        self.browser = StealthBrowser()
        self.app_manager = ApplicationManager()
        self.letter_engine = CoverLetterEngine()
        self.driver = None
        self.applied_jobs = self.load_applied_jobs()
        self.applications_today = 0

    def load_applied_jobs(self) -> pd.DataFrame:
        # Load previously applied jobs to avoid duplicates
        try:
            return pd.read_csv(settings.APPLIED_JOBS_CSV)
        except FileNotFoundError:
            return pd.DataFrame(columns=['job_id', 'company', 'title', 'applied_date'])

    def save_applied_job(self, job_id: str, company: str, title: str) -> None:
        date_str = datetime.utcnow().strftime('%Y-%m-%d')
        new_row = {'job_id': job_id, 'company': company, 'title': title, 'applied_date': date_str}
        self.applied_jobs = pd.concat([self.applied_jobs, pd.DataFrame([new_row])], ignore_index=True)
        self.applied_jobs.drop_duplicates(subset=['job_id'], keep='last', inplace=True)
        self.applied_jobs.to_csv(settings.APPLIED_JOBS_CSV, index=False)

    def emergency_stop_triggered(self) -> bool:
        return os.path.exists(settings.EMERGENCY_STOP_FILE)

    def login(self) -> None:
        """Secure LinkedIn login implementation"""
        driver = self.driver
        driver.get(settings.LINKEDIN_LOGIN_URL)
        try:
            WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.ID, 'username')))
            username_input = driver.find_element(By.ID, 'username')
            password_input = driver.find_element(By.ID, 'password')
            username_input.clear(); username_input.send_keys(personal_data.EMAIL)
            password_input.clear(); password_input.send_keys(personal_data.LINKEDIN_PASSWORD)
            driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]').click()
            # Wait for either feed or 2FA
            WebDriverWait(driver, 20).until(
                EC.any_of(
                    EC.url_contains('/feed'),
                    EC.presence_of_element_located((By.ID, 'input__phone_verification_pin')),
                    EC.presence_of_element_located((By.NAME, 'verifier'))
                )
            )
            logger.info("Login submitted; handle 2FA manually if prompted.")
            # Allow manual 2FA input if present
            time.sleep(10)
        except TimeoutException:
            logger.warning("Login elements not found or timed out")

    def search_jobs(self, query: str, filters: dict) -> None:
        driver = self.driver
        base_url = settings.LINKEDIN_JOBS_URL
        location = filters.get('location', 'Remote')
        easy = 'true' if filters.get('easy_apply') else 'false'
        # NOTE: URL params may change; this is a best-effort starting point
        url = f"{base_url}?keywords={query}&location={location}&f_AL={easy}"
        driver.get(url)
        logger.info(f"Searching jobs for '{query}' in {location} (easy_apply={easy})")
        time.sleep(3)

    def collect_job_cards(self):
        driver = self.driver
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'ul.scaffold-layout__list-container li'))
            )
            return driver.find_elements(By.CSS_SELECTOR, 'ul.scaffold-layout__list-container li')
        except TimeoutException:
            return []

    def get_job_id_from_card(self, job_card) -> str:
        try:
            return job_card.get_attribute('data-occludable-job-id') or ''
        except Exception:
            return ''

    def safe_apply(self, job_card) -> bool:
        driver = self.driver
        # Skip if already applied
        job_id = self.get_job_id_from_card(job_card)
        if job_id and (self.applied_jobs['job_id'] == job_id).any():
            return False

        if not self.app_manager.open_job_and_check_easy_apply(driver, job_card):
            return False

        job_data = self.app_manager.collect_job_data(driver)
        company = job_data.get('company', '')
        if not company:
            return False

        # Blacklist
        if self.app_manager.is_blacklisted(company, search_queries.BLACKLISTED_COMPANIES):
            logger.info(f"Skipping blacklisted company: {company}")
            return False

        # Execute Easy Apply
        success = self.app_manager.easy_apply_flow(driver, job_data)
        if success:
            logger.info(f"Applied to {company} - {job_data.get('title','')}")
            self.save_applied_job(job_id or f"noid-{int(time.time())}", company, job_data.get('title',''))
            return True
        return False

    def run(self) -> None:
        logger.info("Starting LinkedIn Job Bot")
        self.driver = self.browser.create_stealth_driver()
        try:
            self.login()
            for query in search_queries.SEARCH_QUERIES:
                if self.emergency_stop_triggered():
                    logger.warning("Emergency stop file detected; exiting run loop.")
                    break
                self.browser.human_like_delay()
                self.browser.random_mouse_movement()
                self.search_jobs(query['keywords'], query['filters'])
                job_cards = self.collect_job_cards()
                for job_card in job_cards:
                    if self.emergency_stop_triggered():
                        logger.warning("Emergency stop file detected; stopping applications.")
                        break
                    if self.applications_today >= personal_data.MAX_APPLICATIONS_PER_DAY:
                        logger.info("Daily application limit reached.")
                        return
                    applied = self.safe_apply(job_card)
                    if applied:
                        self.applications_today += 1
                    # Randomized pacing
                    self.browser.human_like_delay()
                    self.browser.random_mouse_movement()
        finally:
            self.browser.quit()


if __name__ == "__main__":
    bot = LinkedInJobBot()
    bot.run()
