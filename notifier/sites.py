"""
Site-specific scrapers for different organization career pages
Customize selectors for each organization's website structure
"""
import requests
from bs4 import BeautifulSoup
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import re

logger = logging.getLogger(__name__)

class BaseScraper:
    """Base class for all scrapers"""
    
    def __init__(self, org_name: str, base_url: str):
        self.org_name = org_name
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def fetch_page(self, url: str) -> Optional[str]:
        """Fetch webpage content"""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")
            return None
    
    def extract_jobs(self, html: str) -> List[Dict[str, Any]]:
        """Extract job listings from HTML - to be implemented by child classes"""
        raise NotImplementedError
    
    def scrape(self) -> List[Dict[str, Any]]:
        """Main scrape method"""
        html = self.fetch_page(self.base_url)
        if html:
            jobs = self.extract_jobs(html)
            logger.info(f"Found {len(jobs)} jobs from {self.org_name}")
            return jobs
        return []


class GenericScraper(BaseScraper):
    """
    Generic scraper with common selectors
    Customize CSS selectors based on actual website structure
    """
    
    def extract_jobs(self, html: str) -> List[Dict[str, Any]]:
        soup = BeautifulSoup(html, 'html.parser')
        jobs = []
        
        # Common CSS selectors for job listings - CUSTOMIZE THESE!
        # Try different selectors based on website structure
        
        # Selector 1: Common job listing divs
        job_elements = soup.select(
            'div.job-listing, div.vacancy, div.career-item, '
            'div.job-item, li.job, article.job, .job-card, .position'
        )
        
        # Selector 2: If no matches, try looking for job links
        if not job_elements:
            job_elements = soup.select('a[href*="career"], a[href*="job"], a[href*="vacancy"]')
        
        for element in job_elements[:20]:  # Limit to first 20
            job = self.parse_job_element(element)
            if job:
                jobs.append(job)
        
        return jobs
    
    def parse_job_element(self, element) -> Optional[Dict[str, Any]]:
        """Parse individual job element"""
        try:
            # Extract title
            title_elem = element.select_one(
                'h2, h3, .job-title, .title, a, span.title, .position-title'
            )
            if not title_elem:
                return None
            
            title = title_elem.get_text(strip=True)
            
            # Extract URL
            link_elem = element.select_one('a[href]')
            if link_elem and 'href' in link_elem.attrs:
                url = link_elem['href']
                if not url.startswith('http'):
                    url = requests.compat.urljoin(self.base_url, url)
            else:
                # If no link in element, maybe title is link
                if element.name == 'a' and 'href' in element.attrs:
                    url = element['href']
                    if not url.startswith('http'):
                        url = requests.compat.urljoin(self.base_url, url)
                else:
                    url = self.base_url
            
            # Extract date (optional)
            date_elem = element.select_one(
                '.date, .posted-date, time, .job-date, .timestamp'
            )
            date = date_elem.get_text(strip=True) if date_elem else None
            
            # Clean up date format
            if date:
                date = re.sub(r'\s+', ' ', date).strip()
            
            return {
                'title': title,
                'url': url,
                'date': date,
                'org': self.org_name
            }
            
        except Exception as e:
            logger.debug(f"Error parsing job element: {e}")
            return None


# Organization-specific scrapers (inherit from GenericScraper)

class CloudFactoryScraper(GenericScraper):
    """Scraper for CloudFactory careers page"""
    # Override selectors for CloudFactory's specific structure
    def extract_jobs(self, html: str) -> List[Dict[str, Any]]:
        # Custom implementation for CloudFactory
        soup = BeautifulSoup(html, 'html.parser')
        jobs = []
        
        # Example: CloudFactory might use specific class names
        job_elements = soup.select('.job-opening, .career-opportunity, .vacancy-list li')
        
        for element in job_elements:
            job = self.parse_job_element(element)
            if job:
                jobs.append(job)
        
        return jobs


class LeapfrogScraper(GenericScraper):
    """Scraper for Leapfrog Technology careers page"""
    def extract_jobs(self, html: str) -> List[Dict[str, Any]]:
        soup = BeautifulSoup(html, 'html.parser')
        jobs = []
        
        # Leapfrog might have different structure
        job_elements = soup.select('.job-list-item, .opening, .role-item')
        
        for element in job_elements:
            job = self.parse_job_element(element)
            if job:
                jobs.append(job)
        
        return jobs


class DeerwalkScraper(GenericScraper):
    """Scraper for Deerwalk careers page"""
    def extract_jobs(self, html: str) -> List[Dict[str, Any]]:
        soup = BeautifulSoup(html, 'html.parser')
        jobs = []
        
        # Deerwalk specific selectors
        job_elements = soup.select('.job-posting, .available-position, .career-list div')
        
        for element in job_elements:
            job = self.parse_job_element(element)
            if job:
                jobs.append(job)
        
        return jobs


class DeerwalkTrainingCenterScraper(GenericScraper):
    """Scraper for Deerwalk Training Center careers page"""
    def extract_jobs(self, html: str) -> List[Dict[str, Any]]:
        soup = BeautifulSoup(html, 'html.parser')
        jobs = []
        
        # Deerwalk specific selectors
        job_elements = soup.select('.job-posting, .available-position, .career-list div')
        
        for element in job_elements:
            job = self.parse_job_element(element)
            if job:
                jobs.append(job)
        
        return jobs

# Factory function to get appropriate scraper
def get_scraper(org_name: str, url: str) -> BaseScraper:
    """Get appropriate scraper based on organization"""
    scraper_map = {
        'leapfrog': LeapfrogScraper,
        'deerwalk': DeerwalkScraper,
        'cloudfactory': CloudFactoryScraper,
        'deerwalktrainingcenter': DeerwalkTrainingCenterScraper,
        # Add more organization-specific scrapers here
    }
    
    scraper_class = scraper_map.get(org_name.lower(), GenericScraper)
    return scraper_class(org_name, url)
    