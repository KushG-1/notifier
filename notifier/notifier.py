"""
Desktop notification system
"""
import logging
from typing import List, Dict, Any
from plyer import notification

logger = logging.getLogger(__name__)

class JobNotifier:
    def send_desktop_notification(self, title: str, message: str):
        """Send desktop notification"""
        try:
            notification.notify(
                title=title,
                message=message,
                app_name='Job Monitor',
                timeout=10
            )
            logger.info(f"Desktop notification sent: {title}")
        except Exception as e:
            logger.error(f"Failed to send desktop notification: {e}")

    def notify_new_jobs(self, jobs: List[Dict[str, Any]], keywords: List[str]):
        """Send notifications for new jobs"""
        if not jobs:
            logger.info("No new jobs to notify")
            return
        
        # Send desktop notification
        org_names = ', '.join(set(job['org'] for job in jobs))
        desktop_msg = f"Found {len(jobs)} new jobs from {org_names}"
        self.send_desktop_notification("New Job Postings!", desktop_msg)
        
        
    