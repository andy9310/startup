"""
Local Trade Policy Scraper for Babi Beverage Products
Runs locally without Databricks, stores data in SQLite database
"""

import re
import time
import hashlib
import json
import sqlite3
import requests
from datetime import datetime
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse, urlencode
from bs4 import BeautifulSoup


# Product HS Codes and Keywords
BABI_PRODUCT_HS_CODES = {
    "KOH_COCONUT": {
        "hs_code": "2009.89",
        "description": "Coconut water, not concentrated",
        "keywords": ["coconut water", "coconut juice", "coconut beverage", "coco water"]
    },
    "VIVALOE": {
        "hs_code": "2202.99",
        "description": "Aloe vera beverages, non-alcoholic",
        "keywords": ["aloe vera", "aloe drink", "aloe beverage", "aloin"]
    },
    "NOYU_TEAS": {
        "hs_code": "2202.10",
        "description": "Tea-based beverages, ready to drink",
        "keywords": ["tea beverage", "iced tea", "bubble tea", "tea drink", "rtd tea"]
    }
}

# Target Countries
TARGET_COUNTRIES = {
    "HIGH_PRIORITY": ["US", "CA"],  # United States, Canada
    "MEDIUM_PRIORITY": ["IE", "GB", "DE", "FR"],  # Ireland, UK, Germany, France
    "EXPANSION": ["CN", "HK", "KH", "GU"]  # China, Hong Kong, Cambodia, Guam
}

# Ingredient Watch List
INGREDIENT_WATCH_LIST = {
    "coconut": ["coconut water", "coconut extract", "coconut milk"],
    "aloe": ["aloe vera", "aloe gel", "aloin", "aloe extract"],
    "tea": ["tea extract", "caffeine", "green tea", "black tea"],
    "preservatives": ["sodium benzoate", "potassium sorbate", "citric acid"],
    "sweeteners": ["sugar", "sucrose", "fructose", "stevia", "monk fruit"]
}


class LocalTradeScraper:
    """
    Local scraper for trade policy and tariff data.
    Stores data in SQLite database.
    """
    
    def __init__(self, db_path: str = "babi_trade_data.db"):
        """
        Initialize the scraper.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.scraper_version = "1.0.0"
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": self.user_agent})
        
        # Initialize database
        self.init_database()
        
    def init_database(self):
        """Create database tables if they don't exist."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # SPS/TBT Notifications table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sps_tbt_notifications (
                notification_id TEXT PRIMARY KEY,
                notification_number TEXT,
                notification_type TEXT,
                notifying_country TEXT,
                country_code TEXT,
                title TEXT,
                description TEXT,
                relevant_to_koh BOOLEAN,
                relevant_to_vivaloe BOOLEAN,
                relevant_to_noyu BOOLEAN,
                affected_ingredients TEXT,
                notification_date TEXT,
                comment_deadline TEXT,
                status TEXT,
                source_url TEXT,
                scraped_at TEXT
            )
        """)
        
        # Tariff Rates table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tariff_rates (
                tariff_id TEXT PRIMARY KEY,
                country_code TEXT,
                country_name TEXT,
                hs_code TEXT,
                product_description TEXT,
                tariff_rate REAL,
                tariff_type TEXT,
                effective_date TEXT,
                source_url TEXT,
                scraped_at TEXT
            )
        """)
        
        # Scraping Log table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS scraping_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT,
                status TEXT,
                records_scraped INTEGER,
                error_message TEXT,
                scraped_at TEXT
            )
        """)
        
        conn.commit()
        conn.close()
        print(f"[INFO] Database initialized: {self.db_path}")
        
    def generate_id(self, text: str, prefix: str = "ID") -> str:
        """Generate unique ID from text."""
        hash_id = hashlib.md5(text.encode()).hexdigest()[:12]
        return f"{prefix}_{hash_id}"
    
    def fetch_page(self, url: str, timeout: int = 30) -> Optional[BeautifulSoup]:
        """
        Fetch and parse a webpage.
        
        Args:
            url: URL to fetch
            timeout: Request timeout in seconds
            
        Returns:
            BeautifulSoup object or None if failed
        """
        try:
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            response.encoding = response.apparent_encoding
            return BeautifulSoup(response.text, 'html.parser')
        except Exception as e:
            print(f"[ERROR] Failed to fetch {url}: {e}")
            return None
    
    def is_relevant_to_products(self, text: str) -> Dict[str, bool]:
        """
        Check if text is relevant to Babi's products.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with relevance flags for each brand
        """
        text_lower = text.lower()
        
        relevance = {
            "relevant_to_koh": False,
            "relevant_to_vivaloe": False,
            "relevant_to_noyu": False,
        }
        
        # Check KOH Coconut keywords
        koh_keywords = BABI_PRODUCT_HS_CODES["KOH_COCONUT"]["keywords"]
        if any(kw in text_lower for kw in koh_keywords):
            relevance["relevant_to_koh"] = True
        
        # Check VIVALOE keywords
        vivaloe_keywords = BABI_PRODUCT_HS_CODES["VIVALOE"]["keywords"]
        if any(kw in text_lower for kw in vivaloe_keywords):
            relevance["relevant_to_vivaloe"] = True
        
        # Check NOYU keywords
        noyu_keywords = BABI_PRODUCT_HS_CODES["NOYU_TEAS"]["keywords"]
        if any(kw in text_lower for kw in noyu_keywords):
            relevance["relevant_to_noyu"] = True
        
        return relevance
    
    def extract_ingredient_restrictions(self, text: str) -> List[str]:
        """Extract ingredient restrictions from policy text."""
        text_lower = text.lower()
        found_ingredients = []
        
        # Check all ingredient watch lists
        for product_type, ingredients in INGREDIENT_WATCH_LIST.items():
            for ingredient in ingredients:
                if ingredient in text_lower:
                    found_ingredients.append(ingredient)
        
        return found_ingredients
    
    def scrape_wto_eping_demo(self) -> List[Dict[str, Any]]:
        """
        Demo scraper for WTO ePing platform.
        
        Note: This is a simplified demo. In production, use ePing API:
        https://epingalert.org/api
        
        Returns:
            List of notification dictionaries
        """
        print("[INFO] Scraping WTO ePing notifications (demo mode)...")
        
        # For demo purposes, we'll create sample data
        # In production, you would use the actual ePing API
        
        notifications = []
        
        # Sample notification data
        sample_notifications = [
            {
                "notification_number": "G/SPS/N/USA/3456",
                "notification_type": "SPS",
                "country": "United States",
                "country_code": "US",
                "title": "Proposed Rule on Aloe Vera Beverage Standards",
                "description": "FDA proposes new standards for aloe vera beverages, including maximum aloin content limits.",
                "notification_date": "2024-10-15",
                "comment_deadline": "2024-12-15",
                "status": "Active"
            },
            {
                "notification_number": "G/TBT/N/CAN/789",
                "notification_type": "TBT",
                "country": "Canada",
                "country_code": "CA",
                "title": "Labeling Requirements for Coconut Water Products",
                "description": "New labeling requirements for coconut water products, including country of origin disclosure.",
                "notification_date": "2024-09-20",
                "comment_deadline": "2024-11-20",
                "status": "Active"
            }
        ]
        
        for sample in sample_notifications:
            # Check relevance
            relevance = self.is_relevant_to_products(
                sample["title"] + " " + sample["description"]
            )
            
            # Extract ingredient restrictions
            affected_ingredients = self.extract_ingredient_restrictions(
                sample["description"]
            )
            
            notification = {
                "notification_id": self.generate_id(sample["notification_number"], "EPING"),
                "notification_number": sample["notification_number"],
                "notification_type": sample["notification_type"],
                "notifying_country": sample["country"],
                "country_code": sample["country_code"],
                "title": sample["title"],
                "description": sample["description"],
                **relevance,
                "affected_ingredients": json.dumps(affected_ingredients),
                "notification_date": sample["notification_date"],
                "comment_deadline": sample["comment_deadline"],
                "status": sample["status"],
                "source_url": "https://epingalert.org/",
                "scraped_at": datetime.now().isoformat(),
            }
            
            notifications.append(notification)
        
        print(f"[SUCCESS] Scraped {len(notifications)} ePing notifications")
        return notifications
    
    def scrape_tariff_data_demo(self) -> List[Dict[str, Any]]:
        """
        Demo scraper for tariff data.
        
        Note: In production, use official sources like:
        - USA Trade Online (requires registration)
        - World Bank WITS
        - WTO Tariff Database
        
        Returns:
            List of tariff rate dictionaries
        """
        print("[INFO] Scraping tariff data (demo mode)...")
        
        tariffs = []
        
        # Sample tariff data
        sample_tariffs = [
            {
                "country_code": "US",
                "country_name": "United States",
                "hs_code": "2009.89",
                "product_description": "Coconut water, not concentrated",
                "tariff_rate": 0.0,
                "tariff_type": "MFN",
                "effective_date": "2024-01-01"
            },
            {
                "country_code": "CA",
                "country_name": "Canada",
                "hs_code": "2202.99",
                "product_description": "Aloe vera beverages",
                "tariff_rate": 11.0,
                "tariff_type": "MFN",
                "effective_date": "2024-01-01"
            },
            {
                "country_code": "GB",
                "country_name": "United Kingdom",
                "hs_code": "2202.10",
                "product_description": "Tea-based beverages",
                "tariff_rate": 8.0,
                "tariff_type": "MFN",
                "effective_date": "2024-01-01"
            }
        ]
        
        for sample in sample_tariffs:
            tariff = {
                "tariff_id": self.generate_id(
                    f"{sample['country_code']}_{sample['hs_code']}", 
                    "TARIFF"
                ),
                **sample,
                "source_url": "Demo Data",
                "scraped_at": datetime.now().isoformat(),
            }
            
            tariffs.append(tariff)
        
        print(f"[SUCCESS] Scraped {len(tariffs)} tariff rates")
        return tariffs
    
    def save_notifications(self, notifications: List[Dict[str, Any]]):
        """Save notifications to database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        saved_count = 0
        for notif in notifications:
            try:
                cursor.execute("""
                    INSERT OR REPLACE INTO sps_tbt_notifications 
                    (notification_id, notification_number, notification_type, 
                     notifying_country, country_code, title, description,
                     relevant_to_koh, relevant_to_vivaloe, relevant_to_noyu,
                     affected_ingredients, notification_date, comment_deadline,
                     status, source_url, scraped_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    notif["notification_id"],
                    notif["notification_number"],
                    notif["notification_type"],
                    notif["notifying_country"],
                    notif["country_code"],
                    notif["title"],
                    notif["description"],
                    notif["relevant_to_koh"],
                    notif["relevant_to_vivaloe"],
                    notif["relevant_to_noyu"],
                    notif["affected_ingredients"],
                    notif["notification_date"],
                    notif["comment_deadline"],
                    notif["status"],
                    notif["source_url"],
                    notif["scraped_at"]
                ))
                saved_count += 1
            except Exception as e:
                print(f"[ERROR] Failed to save notification: {e}")
        
        conn.commit()
        conn.close()
        print(f"[SUCCESS] Saved {saved_count} notifications to database")
    
    def save_tariffs(self, tariffs: List[Dict[str, Any]]):
        """Save tariff rates to database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        saved_count = 0
        for tariff in tariffs:
            try:
                cursor.execute("""
                    INSERT OR REPLACE INTO tariff_rates 
                    (tariff_id, country_code, country_name, hs_code,
                     product_description, tariff_rate, tariff_type,
                     effective_date, source_url, scraped_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    tariff["tariff_id"],
                    tariff["country_code"],
                    tariff["country_name"],
                    tariff["hs_code"],
                    tariff["product_description"],
                    tariff["tariff_rate"],
                    tariff["tariff_type"],
                    tariff["effective_date"],
                    tariff["source_url"],
                    tariff["scraped_at"]
                ))
                saved_count += 1
            except Exception as e:
                print(f"[ERROR] Failed to save tariff: {e}")
        
        conn.commit()
        conn.close()
        print(f"[SUCCESS] Saved {saved_count} tariff rates to database")
    
    def log_scraping(self, source: str, status: str, records_scraped: int, error_message: str = None):
        """Log scraping activity."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO scraping_log (source, status, records_scraped, error_message, scraped_at)
            VALUES (?, ?, ?, ?, ?)
        """, (source, status, records_scraped, error_message, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
    
    def run_full_scrape(self):
        """Run full scraping process."""
        print("=" * 70)
        print("BABI TRADE POLICY SCRAPER - LOCAL VERSION")
        print("=" * 70)
        print(f"Database: {self.db_path}")
        print(f"Scraper Version: {self.scraper_version}")
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70)
        
        # Scrape WTO ePing notifications
        try:
            notifications = self.scrape_wto_eping_demo()
            self.save_notifications(notifications)
            self.log_scraping("WTO ePing", "Success", len(notifications))
        except Exception as e:
            print(f"[ERROR] WTO ePing scraping failed: {e}")
            self.log_scraping("WTO ePing", "Failed", 0, str(e))
        
        # Scrape tariff data
        try:
            tariffs = self.scrape_tariff_data_demo()
            self.save_tariffs(tariffs)
            self.log_scraping("Tariff Data", "Success", len(tariffs))
        except Exception as e:
            print(f"[ERROR] Tariff scraping failed: {e}")
            self.log_scraping("Tariff Data", "Failed", 0, str(e))
        
        print("=" * 70)
        print("SCRAPING COMPLETED")
        print("=" * 70)
        
        # Display summary
        self.display_summary()
    
    def display_summary(self):
        """Display summary of scraped data."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Count notifications
        cursor.execute("SELECT COUNT(*) FROM sps_tbt_notifications")
        notif_count = cursor.fetchone()[0]
        
        # Count tariffs
        cursor.execute("SELECT COUNT(*) FROM tariff_rates")
        tariff_count = cursor.fetchone()[0]
        
        # Get recent notifications
        cursor.execute("""
            SELECT notification_number, title, notifying_country 
            FROM sps_tbt_notifications 
            ORDER BY scraped_at DESC 
            LIMIT 5
        """)
        recent_notifs = cursor.fetchall()
        
        print(f"\nTotal Notifications: {notif_count}")
        print(f"Total Tariff Rates: {tariff_count}")
        
        if recent_notifs:
            print("\nRecent Notifications:")
            for notif in recent_notifs:
                print(f"  - {notif[0]}: {notif[1]} ({notif[2]})")
        
        conn.close()


def main():
    """Main execution function."""
    scraper = LocalTradeScraper()
    scraper.run_full_scrape()


if __name__ == "__main__":
    main()
