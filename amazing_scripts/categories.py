"""The fixed set of script categories.

Each category is a top-level folder of the repository, and every script
lives in ``<Category>/<Script-Name>/``. To add a category, add it here and
create the folder; ``tools/build_registry.py --check`` (run in CI) fails on
category folders that are not listed.
"""

from __future__ import annotations

from typing import Dict, NamedTuple


class Category(NamedTuple):
    key: str          # folder name, e.g. "AI-ML"
    title: str        # display name, e.g. "AI / Machine Learning"
    description: str


_CATEGORIES = [
    Category("AI-ML", "AI / Machine Learning",
             "Prediction models, NLP, EDA notebooks and deep learning."),
    Category("Algorithms", "Algorithms & Data Structures",
             "Sorting, searching, linked lists, stacks, queues and visualizers."),
    Category("Audio-Video", "Audio & Video",
             "Record, convert, edit and play audio and video."),
    Category("Automation", "Automation",
             "Email, SMS, browser automation, voice assistants and scheduled tasks."),
    Category("Bots", "Bots",
             "Chatbots and bots for Telegram, Discord, WhatsApp, Instagram and Twitter."),
    Category("Calculators", "Calculators & Converters",
             "Calculators plus unit, currency, number and text converters."),
    Category("Computer-Vision", "Computer Vision",
             "OpenCV detection, tracking, OCR and recognition."),
    Category("Desktop-Apps", "Desktop Apps",
             "GUI productivity apps: clocks, to-do lists, notepads and managers."),
    Category("Developer-Tools", "Developer Tools",
             "GitHub helpers, web frameworks, testing and UI toolkits."),
    Category("Fun", "Fun",
             "Quotes, jokes, turtle art and other small fun scripts."),
    Category("Games", "Games",
             "Terminal, Tkinter and Pygame games, plus AI game agents."),
    Category("Image-Processing", "Image Processing",
             "Filters, watermarks, resizing, ASCII art and QR codes."),
    Category("Networking", "Networking",
             "IP and DNS tools, speed tests, URL shorteners, servers and downloaders."),
    Category("PDF-Documents", "PDF & Documents",
             "PDF, Excel, CSV, JSON and Markdown tools."),
    Category("Scrapers", "Scrapers",
             "Web scrapers, price trackers and public data fetchers."),
    Category("Security", "Security & Cryptography",
             "Ciphers, password tools, steganography, scanners and recon."),
    Category("Social-Media", "Social Media",
             "Downloaders and tools for YouTube, Instagram, LinkedIn, Reddit and more."),
    Category("System-Utilities", "System Utilities",
             "File organizers, backups, monitors, notifications and OS helpers."),
]

CATEGORIES: Dict[str, Category] = {c.key: c for c in _CATEGORIES}


def get_category(key: str) -> Category:
    """Return the category for a folder name, matching case-insensitively."""
    if key in CATEGORIES:
        return CATEGORIES[key]
    for cat in _CATEGORIES:
        if cat.key.lower() == key.lower():
            return cat
    raise KeyError(f"unknown category: {key!r}")
