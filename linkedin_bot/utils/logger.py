"""
LOGGER SETUP
"""
import logging
import os
from config import settings

os.makedirs(os.path.dirname(settings.LOG_FILE), exist_ok=True)

logger = logging.getLogger("linkedin_bot")
logger.setLevel(logging.INFO)

formatter = logging.Formatter(
    fmt='%(asctime)s | %(levelname)s | %(name)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

file_handler = logging.FileHandler(settings.LOG_FILE)
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)

stream_handler = logging.StreamHandler()
stream_handler.setLevel(logging.INFO)
stream_handler.setFormatter(formatter)

if not logger.handlers:
    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)

__all__ = ["logger"]
