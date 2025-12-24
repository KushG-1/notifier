"""
Main job monitoring orchestrator
"""
import logging
import logging.handlers
from typing import List, Dict, Any
import time
from datetime import datetime

from config import TARGET_URLS, KEYWORDS, LOG_FILE, LOG_LEVEL, DB_PATH
from sites import get_scraper
from database import JobDatabase

import config

# Configure logging
def setup_logging():
    """Configure logging with file and console handlers"""
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, LOG_LEVEL))
    
    # File handler with rotation
    file_handler = logging.handlers.RotatingFileHandler(
        LOG_FILE, maxBytes=10485760, backupCount=5
    )
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(file_formatter)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter(
        '%(levelname)s: %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

setup_logging()
logger = logging.getLogger(__name__)

def contains_keywords(text: str, keywords: List[str]) -> bool:
    """Check if text contains any of the keywords"""
    text_lower = text.lower()
    return any(keyword.lower() in text_lower for keyword in keywords)

def check_new_jobs():
    """
    Main function to check for new jobs
    This is the function to call from cron
    """
    logger.info("=" * 60)
    logger.info(f"Starting job check at {datetime.now()}")
    logger.info("=" * 60)
    
    # Initialize components
    db = JobDatabase(DB_PATH)
    all_new_jobs = []
    
    # Scrape each organization's career page
    for org_name, url in TARGET_URLS.items():
        logger.info(f"Checking {org_name}: {url}")
        
        try:
            # Get appropriate scraper
            scraper = get_scraper(org_name, url)
            
            # Scrape jobs
            jobs = scraper.scrape()
            
            # Filter jobs by keywords
            relevant_jobs = [
                job for job in jobs 
                if contains_keywords(job['title'], KEYWORDS)
            ]
            
            logger.info(f"Found {len(relevant_jobs)} relevant jobs from {org_name}")
            
            # Check for new jobs and add to database
            new_jobs_for_org = []
            for job in relevant_jobs:
                if not db.job_exists(job['title'], job['url'], job.get('date')):
                    if db.add_job(job['title'], job['url'], org_name, job.get('date')):
                        new_jobs_for_org.append(job)
            
            if new_jobs_for_org:
                logger.info(f"Found {len(new_jobs_for_org)} NEW jobs from {org_name}")
                all_new_jobs.extend(new_jobs_for_org)
            
            # Respectful delay between requests
            time.sleep(2)
            
        except Exception as e:
            logger.error(f"Error scraping {org_name}: {e}")
            continue
    
    # Send notifications for new jobs
    if all_new_jobs:
        logger.info(f"Total new jobs found: {len(all_new_jobs)}")
        notifier.notify_new_jobs(all_new_jobs, KEYWORDS)
    else:
        logger.info("No new jobs found")
    
    # Cleanup old jobs
    db.cleanup_old_jobs(days=30)
    
    logger.info(f"Job check completed at {datetime.now()}")
    logger.info("=" * 60)
    
    return len(all_new_jobs)

if __name__ == "__main__":
    # Run directly when script is executed
    new_jobs_count = check_new_jobs()
    print(f"Found {new_jobs_count} new jobs")