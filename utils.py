# utils.py
from datetime import datetime
import os
import cv2
import random

def ensure_log_dir():
    log_dir = "Logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    return log_dir

def save_screenshot(img, filename):
    log_dir = ensure_log_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(log_dir, f"{filename}_{timestamp}.png")
    cv2.imwrite(filepath, img)
    print(f"Screenshot saved: {os.path.abspath(filepath)}")

def get_randomized_delay(min_delay, max_delay):
    """Get random delay between min and max values"""
    return random.uniform(min_delay, max_delay)