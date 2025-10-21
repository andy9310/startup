"""
Quick run script for Babi Trade Scraper
Usage: python run_scraper.py
"""

import sys
import os
from datetime import datetime

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from local_trade_scraper import LocalTradeScraper


def main():
    """Run the scraper with user-friendly output."""
    
    print("\n" + "="*70)
    print("  BABI TRADE POLICY SCRAPER")
    print("  Collecting trade policy and tariff data for:")
    print("  - KOH Coconut (100% coconut water)")
    print("  - VIVALOE (Aloe Vera drinks)")
    print("  - NOYU Teas (Functional teas)")
    print("="*70 + "\n")
    
    # Check if database exists
    db_path = "babi_trade_data.db"
    if os.path.exists(db_path):
        print(f"[INFO] Using existing database: {db_path}")
    else:
        print(f"[INFO] Creating new database: {db_path}")
    
    # Initialize and run scraper
    try:
        scraper = LocalTradeScraper(db_path=db_path)
        scraper.run_full_scrape()
        
        print("\n✓ Scraping completed successfully!")
        print(f"\nData saved to: {db_path}")
        print("\nYou can view the data using:")
        print("  1. SQLite Browser (https://sqlitebrowser.org/)")
        print("  2. Python: sqlite3 module")
        print("  3. View script: python view_data.py")
        
    except KeyboardInterrupt:
        print("\n\n[INFO] Scraping interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] Scraping failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
