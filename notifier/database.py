"""
SQLite database operations for job tracking
"""
import sqlite3
import logging
from datetime import datetime
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class JobDatabase:
    def __init__(self, db_path: str = "jobs.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database with required tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS jobs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        url TEXT NOT NULL,
                        date TEXT,
                        org TEXT NOT NULL,
                        scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        UNIQUE(title, url, date)
                    )
                ''')
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_jobs_org_date 
                    ON jobs(org, date DESC)
                ''')
                conn.commit()
                logger.info("Database initialized successfully")
        except sqlite3.Error as e:
            logger.error(f"Database initialization error: {e}")
            raise
    
    def job_exists(self, title: str, url: str, date: str = None) -> bool:
        """Check if a job already exists in database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                if date:
                    cursor.execute(
                        "SELECT 1 FROM jobs WHERE title = ? AND url = ? AND date = ?",
                        (title, url, date)
                    )
                else:
                    cursor.execute(
                        "SELECT 1 FROM jobs WHERE title = ? AND url = ?",
                        (title, url)
                    )
                return cursor.fetchone() is not None
        except sqlite3.Error as e:
            logger.error(f"Error checking job existence: {e}")
            return False
    
    def add_job(self, title: str, url: str, org: str, date: str = None):
        """Add a new job to database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT OR IGNORE INTO jobs (title, url, date, org) VALUES (?, ?, ?, ?)",
                    (title, url, date, org)
                )
                conn.commit()
                if cursor.rowcount > 0:
                    logger.info(f"Added new job: {title}")
                    return True
                return False
        except sqlite3.Error as e:
            logger.error(f"Error adding job: {e}")
            return False
    
    def get_all_jobs(self, org: str = None) -> List[Dict[str, Any]]:
        """Retrieve all jobs from database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                if org:
                    cursor.execute(
                        "SELECT * FROM jobs WHERE org = ? ORDER BY scraped_at DESC",
                        (org,)
                    )
                else:
                    cursor.execute("SELECT * FROM jobs ORDER BY scraped_at DESC")
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Error retrieving jobs: {e}")
            return []
    
    def cleanup_old_jobs(self, days: int = 30):
        """Remove jobs older than specified days"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "DELETE FROM jobs WHERE scraped_at < datetime('now', '-? days')",
                    (days,)
                )
                deleted = cursor.rowcount
                conn.commit()
                if deleted > 0:
                    logger.info(f"Cleaned up {deleted} old jobs")
        except sqlite3.Error as e:
            logger.error(f"Error cleaning up old jobs: {e}")