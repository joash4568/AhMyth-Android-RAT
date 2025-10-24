"""
ADVANCED BROWSER CONFIGURATION - Critical for avoiding detection
"""
from __future__ import annotations
import os
import random
import time
from typing import Optional

import undetected_chromedriver as uc
from selenium.webdriver.chrome.options import Options
from selenium_stealth import stealth
from fake_useragent import UserAgent

from config import settings
from utils.logger import logger

try:
    import pyautogui
except Exception:
    pyautogui = None
    logger.warning("pyautogui not available; mouse movement simulation disabled")


class StealthBrowser:
    def __init__(self):
        self.driver: Optional[uc.Chrome] = None
        self.ua = UserAgent()

    def create_stealth_driver(self) -> uc.Chrome:
        """Create a stealth Chrome driver that mimics human behavior"""
        chrome_options = Options()

        # Stealth configurations
        chrome_options.add_argument(f"--user-agent={self.ua.random}")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"]) \
            if hasattr(chrome_options, 'add_experimental_option') else None
        chrome_options.add_experimental_option('useAutomationExtension', False) \
            if hasattr(chrome_options, 'add_experimental_option') else None

        # Headless toggle
        if settings.HEADLESS:
            chrome_options.add_argument("--headless=new")
            chrome_options.add_argument("--window-size=1920,1080")

        # Kali Linux specific optimizations
        chrome_options.add_argument("--remote-debugging-port=9222")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--lang=en-US")

        logger.info("Launching undetected_chromedriver with stealth options")
        self.driver = uc.Chrome(options=chrome_options)

        # Apply stealth modifications
        stealth(self.driver,
                languages=["en-US", "en"],
                vendor="Google Inc.",
                platform="Win32",
                webgl_vendor="Intel Inc.",
                renderer="Intel Iris OpenGL Engine",
                fix_hairline=True,
                )

        # Additional anti-detection
        try:
            self.driver.execute_script(
                "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
            )
        except Exception as exc:
            logger.debug(f"Failed to mask webdriver property: {exc}")

        # Set a common viewport size
        try:
            self.driver.set_window_size(1280, 900)
        except Exception:
            pass

        return self.driver

    def human_like_delay(self, min_sec: int = None, max_sec: int = None) -> None:
        """Random delays to mimic human behavior"""
        min_v = min_sec if min_sec is not None else settings.RATE_LIMIT_MIN_SEC
        max_v = max_sec if max_sec is not None else settings.RATE_LIMIT_MAX_SEC
        delay = random.uniform(min_v, max_v)
        logger.debug(f"Sleeping for {delay:.2f}s to mimic human delay")
        time.sleep(delay)

    def random_mouse_movement(self) -> None:
        """Simulate random mouse movements using pyautogui if available"""
        if pyautogui is None:
            return
        try:
            width, height = pyautogui.size()
            for _ in range(random.randint(2, 5)):
                x = random.randint(0, max(1, width - 1))
                y = random.randint(0, max(1, height - 1))
                duration = random.uniform(0.2, 0.8)
                pyautogui.moveTo(x, y, duration=duration)
                time.sleep(random.uniform(0.1, 0.4))
        except Exception as exc:
            logger.debug(f"Mouse movement failed: {exc}")

    def quit(self) -> None:
        if self.driver is not None:
            try:
                self.driver.quit()
            except Exception:
                pass
            finally:
                self.driver = None
