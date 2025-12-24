
import time
import schedule
import logging
from scraper import check_new_jobs
import sys

def test_scraping():
    """Test the scraping functionality"""
    print("🧪 Testing job vacancy monitor...")
    print("-" * 50)
    
    try:
        new_jobs = check_new_jobs()
        print(f"✅ Test completed. Found {new_jobs} new jobs.")
        return True
    except Exception as e:
        print(f"❌ Test failed: {e}")
        logging.error(f"Test failed: {e}")
        return False

def run_scheduled():
    """Run on schedule for testing"""
    print("⏰ Starting scheduled job monitoring...")
    print("Press Ctrl+C to stop")
    
    # Schedule to run every hour
    schedule.every().hour.do(check_new_jobs)
    
    # Run immediately on start
    check_new_jobs()
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        print("\n🛑 Stopping scheduled monitoring...")

def run_once():
    """Run once and exit"""
    check_new_jobs()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "test":
            test_scraping()
        elif command == "schedule":
            run_scheduled()
        elif command == "once":
            run_once()
        elif command == "help":
            print("""
            Usage: python run.py [command]
            
            Commands:
              test     - Run a test scrape
              schedule - Run with hourly scheduling (for testing)
              once     - Run once and exit (for cron)
              help     - Show this help message
              
            If no command provided, runs once.
            """)
        else:
            print(f"Unknown command: {command}")
            print("Use 'python run.py help' for usage information")
    else:
        # Default: run once
        run_once()