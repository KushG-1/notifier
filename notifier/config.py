"""
Configuration for Job Vacancy Monitor
Replace with your actual credentials and URLs
"""

# Organization career page URLs (Nepali organizations)
TARGET_URLS = {
    "deerwalktrainingcenter": "https://jobs.deerwalktrainingcenter.com",  # Example URL
    "leapfrog": "https://career.lftechnology.com",
    "cloudfactory": "https://www.cloudfactory.com/careers/data-specialist",  # Example URL # Example URL
    "deerwalk": "https://deerwalk.com/careers",
}

# Job Keywords to filter for (case-insensitive)
KEYWORDS = [
    "data science", "data scientist",
    "python", "machine learning", "ml",
    "internship", "intern", "trainee",
    "ai", "artificial intelligence",
    "analyst", "analytics",
    "engineer", "developer"
]

# Database configuration
DB_PATH = "jobs.db"

# Logging configuration
LOG_FILE = "scraper.log"
LOG_LEVEL = "INFO"

# Scraping configuration
REQUEST_TIMEOUT = 30
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"