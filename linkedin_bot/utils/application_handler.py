"""
APPLICATION LOGIC: Easy Apply flow, filtering, and submission
"""
from __future__ import annotations
import os
import random
import time
from typing import Dict, List, Optional

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from utils.logger import logger
from config import settings
from utils.cover_letter_generator import CoverLetterEngine


class ApplicationManager:
    def __init__(self):
        self.cover_engine = CoverLetterEngine()

    def is_blacklisted(self, company_name: str, blacklist: List[str]) -> bool:
        return any(b.lower() in company_name.lower() for b in blacklist)

    def open_job_and_check_easy_apply(self, driver, job_element) -> bool:
        try:
            job_element.click()
            time.sleep(1.5)
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'div.jobs-details-top-card'))
            )
            buttons = driver.find_elements(By.CSS_SELECTOR, 'button.jobs-apply-button')
            for btn in buttons:
                if 'easy apply' in btn.text.lower():
                    return True
            return False
        except Exception as exc:
            logger.debug(f"Failed to open job or detect Easy Apply: {exc}")
            return False

    def collect_job_data(self, driver) -> Dict[str, str]:
        data: Dict[str, str] = {}
        try:
            data['title'] = driver.find_element(By.CSS_SELECTOR, 'h1.top-card-layout__title').text.strip()
        except Exception:
            data['title'] = ''
        try:
            data['company'] = driver.find_element(By.CSS_SELECTOR, 'a.topcard__org-name-link, span.topcard__flavor').text.strip()
        except Exception:
            data['company'] = ''
        try:
            data['description'] = driver.find_element(By.CSS_SELECTOR, 'div.jobs-description').text
        except Exception:
            data['description'] = ''
        return data

    def build_cover_letter(self, job_data: Dict[str, str]) -> str:
        # Infer job type based on title
        title = job_data.get('title', '').lower()
        job_type = 'general'
        if any(k in title for k in ['ai', 'ml', 'machine', 'data']):
            job_type = 'ai_training'
        elif any(k in title for k in ['writer', 'content', 'editor', 'copy']):
            job_type = 'content_writing'
        return self.cover_engine.generate_cover_letter(job_data, job_type)

    def upload_resume(self, driver, resume_path: str) -> bool:
        try:
            upload_input = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="file"]'))
            )
            upload_input.send_keys(os.path.abspath(resume_path))
            time.sleep(1.5)
            return True
        except Exception as exc:
            logger.debug(f"Resume upload failed: {exc}")
            return False

    def fill_textarea_if_present(self, driver, text: str) -> None:
        try:
            textareas = driver.find_elements(By.CSS_SELECTOR, 'textarea')
            for ta in textareas:
                if ta.is_displayed() and ta.is_enabled():
                    try:
                        ta.clear()
                    except Exception:
                        pass
                    ta.send_keys(text)
                    break
        except Exception:
            pass

    def easy_apply_flow(self, driver, job_data: Dict[str, str]) -> bool:
        try:
            apply_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, 'button.jobs-apply-button'))
            )
            apply_button.click()

            # Wait for modal
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'div.jobs-easy-apply-modal'))
            )

            # Resume selection
            resume_path = self.cover_engine.select_resume(job_data)
            self.upload_resume(driver, resume_path)

            # Cover letter
            cover_text = self.build_cover_letter(job_data)
            self.fill_textarea_if_present(driver, cover_text)

            # Click through steps until Submit or Review
            while True:
                try:
                    next_button = driver.find_element(By.CSS_SELECTOR, 'button[aria-label="Continue to next step"], button[aria-label="Review your application"], button[aria-label="Submit application"]')
                    if not next_button.is_enabled():
                        # try to answer required questions minimally
                        self.answer_basic_questions(driver)
                    next_button.click()
                    time.sleep(1.0)
                    if 'Submit' in next_button.get_attribute('aria-label'):
                        break
                except NoSuchElementException:
                    break
                except Exception:
                    break

            # Submit or hold for review mode
            try:
                submit_button = driver.find_element(By.CSS_SELECTOR, 'button[aria-label="Submit application"]')
                if settings.REVIEW_BEFORE_SUBMIT:
                    logger.info("Review mode enabled; pausing before submission")
                    time.sleep(settings.REVIEW_WAIT_SECONDS)
                    # Close modal without submitting to allow manual review
                    try:
                        close_btn = driver.find_element(By.CSS_SELECTOR, 'button[aria-label="Dismiss"]')
                        close_btn.click()
                        time.sleep(1.0)
                    except Exception:
                        pass
                    return False
                submit_button.click()
                time.sleep(1.5)
                return True
            except Exception:
                return False
        except TimeoutException:
            return False
        except Exception as exc:
            logger.debug(f"Easy apply flow error: {exc}")
            return False

    def answer_basic_questions(self, driver) -> None:
        # Heuristic answers for common checkboxes/selects
        try:
            checkboxes = driver.find_elements(By.CSS_SELECTOR, 'input[type="checkbox"]')
            for cb in checkboxes:
                aria_label = (cb.get_attribute('aria-label') or '').lower()
                if any(k in aria_label for k in ['authorized', 'work authorization', 'eligible']) and not cb.is_selected():
                    cb.click()
        except Exception:
            pass
        try:
            radios = driver.find_elements(By.CSS_SELECTOR, 'input[type="radio"]')
            for r in radios:
                name = (r.get_attribute('name') or '').lower()
                if any(k in name for k in ['sponsor', 'visa']):
                    if (r.get_attribute('value') or '').lower() in ['no', 'false']:
                        r.click()
                        break
        except Exception:
            pass
