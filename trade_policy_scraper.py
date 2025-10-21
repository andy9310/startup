"""
Trade Policy and Tariff Scraper for Babi Beverage Products

This scraper collects regulatory information, tariffs, and trade policies
for KOH Coconut, VIVALOE, and NOYU Teas from official sources.

Data Sources:
- U.S. Census Bureau's USA Trade Online
- WTO ePing (SPS & TBT notifications)
- World Bank WITS (UNCTAD TRAINS)
- WTO Tariff & Trade Data
"""

import re
import time
import hashlib
import json
import requests
from datetime import datetime
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse, urlencode

from bs4 import BeautifulSoup
from pyspark.sql import SparkSession, DataFrame
from pyspark.sql.functions import col, lit, current_timestamp

from trade_policy_schema import (
    TRADE_POLICY_SCHEMA,
    TARIFF_RATE_SCHEMA,
    SPS_TBT_NOTIFICATION_SCHEMA,
    BABI_PRODUCT_HS_CODES,
    TARGET_COUNTRIES,
    INGREDIENT_WATCH_LIST,
    DATA_SOURCES
)


class TradePolicyScraper:
    """
    Scraper for trade policy and tariff data related to Babi's beverage products.
    Designed to run in Databricks with PySpark.
    """
    
    def __init__(self, spark: SparkSession, output_path: str = "/dbfs/babi_trade_policy/"):
        """
        Initialize the scraper.
        
        Args:
            spark: SparkSession instance
            output_path: DBFS path for output data
        """
        self.spark = spark
        self.output_path = output_path
        self.scraper_version = "1.0.0"
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": self.user_agent})
        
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
    
    def extract_ingredient_restrictions(self, text: str) -> Dict[str, List[str]]:
        """Extract ingredient restrictions from policy text."""
        text_lower = text.lower()
        
        restrictions = {
            "ingredient_restrictions": [],
            "banned_ingredients": [],
            "restricted_ingredients": [],
        }
        
        # Check for banned/restricted keywords
        ban_keywords = ["banned", "prohibited", "not permitted", "forbidden"]
        restrict_keywords = ["restricted", "limited", "maximum", "limit"]
        
        # Check all ingredient watch lists
        for product_type, ingredients in INGREDIENT_WATCH_LIST.items():
            for ingredient in ingredients:
                if ingredient in text_lower:
                    # Check if banned
                    for ban_kw in ban_keywords:
                        if ban_kw in text_lower and ingredient in text_lower:
                            restrictions["banned_ingredients"].append(ingredient)
                            break
                    
                    # Check if restricted
                    for restrict_kw in restrict_keywords:
                        if restrict_kw in text_lower and ingredient in text_lower:
                            restrictions["restricted_ingredients"].append(ingredient)
                            break
                    
                    restrictions["ingredient_restrictions"].append(ingredient)
        
        return restrictions
    
    # ========================================================================
    # WTO ePing Scraper (SPS & TBT Notifications)
    # ========================================================================
    
    def scrape_wto_eping(self, max_pages: int = 10) -> List[Dict[str, Any]]:
        """
        Scrape WTO ePing platform for SPS and TBT notifications.
        
        Args:
            max_pages: Maximum number of pages to scrape
            
        Returns:
            List of notification dictionaries
        """
        print("[INFO] Scraping WTO ePing notifications...")
        
        base_url = "https://epingalert.org/en/Search/Index"
        notifications = []
        
        # Search parameters for beverage-related notifications
        search_terms = [
            "coconut water",
            "aloe vera",
            "tea beverage",
            "beverage",
            "food additive",
            "labeling",
        ]
        
        for search_term in search_terms:
            print(f"[INFO] Searching for: {search_term}")
            
            # Note: ePing has an API, but for demonstration we'll show the structure
            # In production, use their API: https://epingalert.org/api
            
            params = {
                "SearchText": search_term,
                "PageSize": 50,
            }
            
            try:
                # This is a placeholder - actual implementation would use ePing API
                url = f"{base_url}?{urlencode(params)}"
                soup = self.fetch_page(url)
                
                if not soup:
                    continue
                
                # Parse notification results
                # Note: Actual parsing depends on ePing's HTML structure
                notification_items = soup.find_all("div", class_="notification-item")
                
                for item in notification_items[:20]:  # Limit per search
                    notification = self.parse_eping_notification(item)
                    if notification:
                        notifications.append(notification)
                
                time.sleep(2)  # Rate limiting
                
            except Exception as e:
                print(f"[ERROR] Scraping ePing for '{search_term}': {e}")
        
        print(f"[SUCCESS] Scraped {len(notifications)} ePing notifications")
        return notifications
    
    def parse_eping_notification(self, item_soup: BeautifulSoup) -> Optional[Dict[str, Any]]:
        """Parse a single ePing notification item."""
        try:
            # Extract notification details
            # Note: This is a template - adjust based on actual HTML structure
            
            title = item_soup.find("h3")
            title_text = title.get_text(strip=True) if title else ""
            
            description = item_soup.find("div", class_="description")
            desc_text = description.get_text(strip=True) if description else ""
            
            # Check relevance
            relevance = self.is_relevant_to_products(title_text + " " + desc_text)
            
            # Only include if relevant to at least one product
            if not any(relevance.values()):
                return None
            
            # Extract country
            country_tag = item_soup.find("span", class_="country")
            country = country_tag.get_text(strip=True) if country_tag else ""
            
            # Extract notification number
            notif_num = item_soup.find("span", class_="notification-number")
            notif_number = notif_num.get_text(strip=True) if notif_num else ""
            
            # Extract dates
            date_tag = item_soup.find("span", class_="date")
            date_str = date_tag.get_text(strip=True) if date_tag else ""
            
            # Extract ingredient restrictions
            restrictions = self.extract_ingredient_restrictions(desc_text)
            
            notification = {
                "notification_id": self.generate_id(notif_number, "EPING"),
                "notification_number": notif_number,
                "notification_type": "SPS" if "SPS" in notif_number else "TBT",
                "notifying_country": country,
                "country_code": "",  # Would need country code mapping
                "title": title_text,
                "description": desc_text,
                "objective": "",
                "rationale": "",
                "products_covered": [],
                "hs_codes": [],
                "relevant_to_beverages": True,
                **relevance,
                "proposed_measures": desc_text,
                "affected_ingredients": restrictions["ingredient_restrictions"],
                "new_requirements": "",
                "changes_from_current": "",
                "notification_date": None,
                "proposed_adoption_date": None,
                "final_adoption_date": None,
                "comment_deadline": None,
                "status": "Active",
                "comments_received": 0,
                "enquiry_point": "",
                "contact_email": "",
                "document_links": [],
                "source_url": "https://epingalert.org/",
                "scraped_at": datetime.now(),
            }
            
            return notification
            
        except Exception as e:
            print(f"[ERROR] Parsing ePing notification: {e}")
            return None
    
    # ========================================================================
    # USA Trade Online Scraper
    # ========================================================================
    
    def scrape_usa_trade_online(self) -> List[Dict[str, Any]]:
        """
        Scrape U.S. Census Bureau's USA Trade Online for tariff data.
        
        Note: USA Trade Online requires registration and has data access restrictions.
        This is a template showing the structure.
        
        Returns:
            List of tariff rate dictionaries
        """
        print("[INFO] Scraping USA Trade Online...")
        
        tariffs = []
        
        # HS codes for Babi products
        hs_codes = [
            BABI_PRODUCT_HS_CODES["KOH_COCONUT"]["primary"],
            BABI_PRODUCT_HS_CODES["VIVALOE"]["primary"],
            BABI_PRODUCT_HS_CODES["NOYU_TEAS"]["primary"],
        ]
        
        for hs_code in hs_codes:
            print(f"[INFO] Looking up HS code: {hs_code}")
            
            # Note: Actual implementation would use USA Trade Online API or data download
            # This is a placeholder structure
            
            tariff = {
                "tariff_id": self.generate_id(f"US_{hs_code}", "TARIFF"),
                "country_code": "US",
                "country_name": "United States",
                "hs_code": hs_code,
                "hs_code_6digit": hs_code[:6] if len(hs_code) >= 6 else hs_code,
                "hs_code_8digit": hs_code,
                "product_description": self.get_hs_description(hs_code),
                "mfn_rate": 0.0,  # Would be scraped from actual data
                "preferential_rate": 0.0,
                "fta_rate": 0.0,
                "tariff_type": "MFN",
                "unit": "ad valorem",
                "vat_rate": 0.0,
                "excise_tax": 0.0,
                "other_charges": "",
                "product_type": self.get_product_type_from_hs(hs_code),
                "relevant_brand": self.get_brand_from_hs(hs_code),
                "source": "USA Trade Online",
                "source_url": "https://usatrade.census.gov/",
                "effective_date": None,
                "scraped_at": datetime.now(),
            }
            
            tariffs.append(tariff)
        
        print(f"[SUCCESS] Scraped {len(tariffs)} USA tariff records")
        return tariffs
    
    # ========================================================================
    # World Bank WITS Scraper
    # ========================================================================
    
    def scrape_world_bank_wits(self, countries: List[str] = None) -> List[Dict[str, Any]]:
        """
        Scrape World Bank WITS for tariff and non-tariff measures.
        
        Args:
            countries: List of country codes to scrape
            
        Returns:
            List of tariff dictionaries
        """
        print("[INFO] Scraping World Bank WITS...")
        
        if countries is None:
            countries = [c["code"] for c in TARGET_COUNTRIES["HIGH_PRIORITY"]]
        
        tariffs = []
        
        # WITS API endpoint (public data)
        base_url = "https://wits.worldbank.org/API/V1/SDMX/V21/datasource/tradestats-tariff/reporter"
        
        for country_code in countries:
            for product_key, product_info in BABI_PRODUCT_HS_CODES.items():
                hs_code = product_info["primary"]
                
                print(f"[INFO] Fetching {country_code} tariff for {hs_code}")
                
                try:
                    # Note: Actual WITS API call would go here
                    # This is a placeholder structure
                    
                    tariff = {
                        "tariff_id": self.generate_id(f"{country_code}_{hs_code}", "TARIFF"),
                        "country_code": country_code,
                        "country_name": self.get_country_name(country_code),
                        "hs_code": hs_code,
                        "hs_code_6digit": hs_code[:6] if len(hs_code) >= 6 else hs_code,
                        "hs_code_8digit": hs_code,
                        "product_description": product_info["description"],
                        "mfn_rate": 0.0,  # Would be from API
                        "preferential_rate": 0.0,
                        "fta_rate": 0.0,
                        "tariff_type": "MFN",
                        "unit": "ad valorem",
                        "vat_rate": 0.0,
                        "excise_tax": 0.0,
                        "other_charges": "",
                        "product_type": product_key.replace("_", " ").title(),
                        "relevant_brand": product_key.split("_")[0],
                        "source": "World Bank WITS",
                        "source_url": "https://wits.worldbank.org/",
                        "effective_date": None,
                        "scraped_at": datetime.now(),
                    }
                    
                    tariffs.append(tariff)
                    time.sleep(1)  # Rate limiting
                    
                except Exception as e:
                    print(f"[ERROR] Fetching WITS data for {country_code}/{hs_code}: {e}")
        
        print(f"[SUCCESS] Scraped {len(tariffs)} WITS tariff records")
        return tariffs
    
    # ========================================================================
    # WTO Tariff Data Scraper
    # ========================================================================
    
    def scrape_wto_tariff_data(self, countries: List[str] = None) -> List[Dict[str, Any]]:
        """
        Scrape WTO Tariff Download Facility.
        
        Args:
            countries: List of country codes
            
        Returns:
            List of tariff dictionaries
        """
        print("[INFO] Scraping WTO Tariff Data...")
        
        if countries is None:
            countries = [c["code"] for c in TARGET_COUNTRIES["HIGH_PRIORITY"]]
        
        tariffs = []
        
        # WTO provides downloadable tariff data
        # Note: Actual implementation would download and parse CSV/Excel files
        
        for country_code in countries:
            for product_key, product_info in BABI_PRODUCT_HS_CODES.items():
                hs_code = product_info["primary"]
                
                print(f"[INFO] Processing WTO tariff for {country_code}/{hs_code}")
                
                tariff = {
                    "tariff_id": self.generate_id(f"WTO_{country_code}_{hs_code}", "TARIFF"),
                    "country_code": country_code,
                    "country_name": self.get_country_name(country_code),
                    "hs_code": hs_code,
                    "hs_code_6digit": hs_code[:6] if len(hs_code) >= 6 else hs_code,
                    "hs_code_8digit": hs_code,
                    "product_description": product_info["description"],
                    "mfn_rate": 0.0,
                    "preferential_rate": 0.0,
                    "fta_rate": 0.0,
                    "tariff_type": "MFN",
                    "unit": "ad valorem",
                    "vat_rate": 0.0,
                    "excise_tax": 0.0,
                    "other_charges": "",
                    "product_type": product_key.replace("_", " ").title(),
                    "relevant_brand": product_key.split("_")[0],
                    "source": "WTO Tariff Data",
                    "source_url": "https://www.wto.org/english/tratop_e/tariffs_e/tariff_data_e.htm",
                    "effective_date": None,
                    "scraped_at": datetime.now(),
                }
                
                tariffs.append(tariff)
        
        print(f"[SUCCESS] Scraped {len(tariffs)} WTO tariff records")
        return tariffs
    
    # ========================================================================
    # Helper Methods
    # ========================================================================
    
    def get_hs_description(self, hs_code: str) -> str:
        """Get product description for HS code."""
        for product_info in BABI_PRODUCT_HS_CODES.values():
            if product_info["primary"] == hs_code:
                return product_info["description"]
        return ""
    
    def get_product_type_from_hs(self, hs_code: str) -> str:
        """Get product type from HS code."""
        for product_key, product_info in BABI_PRODUCT_HS_CODES.items():
            if product_info["primary"] == hs_code:
                return product_key.replace("_", " ").title()
        return "Unknown"
    
    def get_brand_from_hs(self, hs_code: str) -> str:
        """Get brand name from HS code."""
        for product_key, product_info in BABI_PRODUCT_HS_CODES.items():
            if product_info["primary"] == hs_code:
                return product_key.split("_")[0]
        return "Unknown"
    
    def get_country_name(self, country_code: str) -> str:
        """Get country name from code."""
        for priority_level in TARGET_COUNTRIES.values():
            for country in priority_level:
                if country["code"] == country_code:
                    return country["name"]
        return country_code
    
    # ========================================================================
    # Data Processing and Storage
    # ========================================================================
    
    def save_to_delta(self, data: List[Dict[str, Any]], table_name: str, schema: Any):
        """
        Save scraped data to Delta Lake.
        
        Args:
            data: List of dictionaries
            table_name: Delta table name
            schema: PySpark schema
        """
        if not data:
            print(f"[WARNING] No data to save for {table_name}")
            return
        
        # Convert to DataFrame
        df = self.spark.createDataFrame(data, schema=schema)
        
        # Save to Delta
        delta_path = f"{self.output_path}/delta/{table_name}"
        
        df.write.format("delta") \
            .mode("append") \
            .save(delta_path)
        
        # Register table
        self.spark.sql(f"""
            CREATE TABLE IF NOT EXISTS {table_name}
            USING DELTA
            LOCATION '{delta_path}'
        """)
        
        print(f"[SUCCESS] Saved {len(data)} records to {table_name}")
    
    def run_full_scrape(self):
        """Run complete scraping workflow for all data sources."""
        print("="*80)
        print("Starting Babi Trade Policy Scraper")
        print("="*80)
        
        # 1. Scrape WTO ePing notifications
        eping_data = self.scrape_wto_eping()
        if eping_data:
            self.save_to_delta(eping_data, "babi_sps_tbt_notifications", SPS_TBT_NOTIFICATION_SCHEMA)
        
        # 2. Scrape USA Trade Online
        usa_tariffs = self.scrape_usa_trade_online()
        if usa_tariffs:
            self.save_to_delta(usa_tariffs, "babi_tariff_rates", TARIFF_RATE_SCHEMA)
        
        # 3. Scrape World Bank WITS
        wits_tariffs = self.scrape_world_bank_wits()
        if wits_tariffs:
            self.save_to_delta(wits_tariffs, "babi_tariff_rates", TARIFF_RATE_SCHEMA)
        
        # 4. Scrape WTO Tariff Data
        wto_tariffs = self.scrape_wto_tariff_data()
        if wto_tariffs:
            self.save_to_delta(wto_tariffs, "babi_tariff_rates", TARIFF_RATE_SCHEMA)
        
        print("="*80)
        print("Scraping Complete!")
        print("="*80)


# ============================================================================
# Standalone Functions for Databricks Notebook
# ============================================================================

def create_trade_policy_scraper(spark: SparkSession):
    """
    Create and return a TradePolicyScraper instance.
    
    Usage in Databricks:
    ```
    scraper = create_trade_policy_scraper(spark)
    scraper.run_full_scrape()
    ```
    """
    return TradePolicyScraper(spark)


if __name__ == "__main__":
    print("This module is designed to run in Databricks environment.")
    print("Import and use in a Databricks notebook.")
