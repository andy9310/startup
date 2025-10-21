"""
Databricks-Compatible Web Scraper for Babi Sales Intelligence

This scraper is designed to run in Databricks environment using PySpark
for distributed scraping and data processing.

Usage in Databricks:
1. Upload this file and databricks_schema.py to DBFS
2. Create a cluster with required libraries
3. Run as a Databricks job or notebook
"""

import re
import time
import hashlib
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse

# Databricks/PySpark imports
from pyspark.sql import SparkSession, DataFrame
from pyspark.sql.functions import udf, col, lit, current_timestamp
from pyspark.sql.types import StringType, ArrayType, DoubleType

# Standard scraping libraries (install via cluster libraries)
import requests
from bs4 import BeautifulSoup

# Import schemas
from databricks_schema import (
    PARTNER_SCHEMA, 
    COMPETITOR_PRODUCT_SCHEMA,
    MARKET_INTELLIGENCE_SCHEMA,
    RETAIL_LOCATION_SCHEMA,
    LEAD_SCORING_CRITERIA
)


class BabiSalesIntelligenceScraper:
    """
    Main scraper class for Babi's sales intelligence system.
    Designed to run in Databricks with PySpark.
    """
    
    def __init__(self, spark: SparkSession, output_path: str = "/dbfs/babi_sales_intelligence/"):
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
        
    def generate_id(self, url: str, prefix: str = "ID") -> str:
        """Generate unique ID from URL and timestamp."""
        timestamp = datetime.now().isoformat()
        hash_input = f"{url}_{timestamp}"
        hash_id = hashlib.md5(hash_input.encode()).hexdigest()[:12]
        return f"{prefix}_{hash_id}"
    
    def fetch_page(self, url: str, timeout: int = 10) -> Optional[BeautifulSoup]:
        """
        Fetch and parse a webpage.
        
        Args:
            url: URL to fetch
            timeout: Request timeout in seconds
            
        Returns:
            BeautifulSoup object or None if failed
        """
        try:
            headers = {"User-Agent": self.user_agent}
            response = requests.get(url, headers=headers, timeout=timeout)
            response.encoding = response.apparent_encoding
            return BeautifulSoup(response.text, 'html.parser')
        except Exception as e:
            print(f"[ERROR] Failed to fetch {url}: {e}")
            return None
    
    def extract_contact_info(self, soup: BeautifulSoup, text: str) -> Dict[str, str]:
        """Extract contact information from page."""
        contact_info = {
            "email": "",
            "phone": "",
            "address": "",
        }
        
        # Extract email
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
        if email_match:
            contact_info["email"] = email_match.group(0)
        
        # Extract phone
        phone_patterns = [
            r'\+?1?\s*\(?(\d{3})\)?[\s.-]?(\d{3})[\s.-]?(\d{4})',  # US format
            r'\+?\d{1,3}[\s.-]?\d{2,4}[\s.-]?\d{3,4}[\s.-]?\d{3,4}',  # International
        ]
        for pattern in phone_patterns:
            phone_match = re.search(pattern, text)
            if phone_match:
                contact_info["phone"] = phone_match.group(0)
                break
        
        # Extract address (basic approach)
        address_keywords = ['address', 'location', 'headquarter', 'office']
        for keyword in address_keywords:
            idx = text.lower().find(keyword)
            if idx != -1:
                # Get next 150 characters after keyword
                contact_info["address"] = text[idx:idx+150].strip()
                break
        
        return contact_info
    
    def extract_business_type(self, soup: BeautifulSoup, text: str) -> str:
        """Determine business type from page content."""
        text_lower = text.lower()
        
        business_types = {
            "Distributor": ["distributor", "distribution", "wholesale distributor"],
            "Wholesaler": ["wholesaler", "wholesale", "bulk supplier"],
            "Importer": ["importer", "import", "importing"],
            "Retailer": ["retailer", "retail store", "grocery store", "supermarket"],
            "HORECA": ["hotel", "restaurant", "cafe", "catering", "food service"],
            "Manufacturer": ["manufacturer", "producer", "factory"],
        }
        
        for btype, keywords in business_types.items():
            if any(kw in text_lower for kw in keywords):
                return btype
        
        return "Unknown"
    
    def extract_product_categories(self, soup: BeautifulSoup, text: str) -> List[str]:
        """Extract product categories from page."""
        categories = []
        text_lower = text.lower()
        
        category_keywords = {
            "Beverages": ["beverage", "drink", "juice"],
            "Coconut Water": ["coconut water", "coconut drink"],
            "Aloe Vera": ["aloe vera", "aloe drink"],
            "Tea": ["tea", "iced tea", "bubble tea"],
            "Health Foods": ["health food", "organic", "natural"],
            "Functional Beverages": ["functional beverage", "energy drink", "sports drink"],
        }
        
        for category, keywords in category_keywords.items():
            if any(kw in text_lower for kw in keywords):
                categories.append(category)
        
        return categories if categories else ["General"]
    
    def check_competing_products(self, soup: BeautifulSoup, text: str) -> Dict[str, Any]:
        """Check for competing coconut water and aloe vera products."""
        text_lower = text.lower()
        
        # Common competing brands
        coconut_brands = ["vita coco", "zico", "harmless harvest", "c2o", "taste nirvana"]
        aloe_brands = ["okf", "aloe gloe", "lily of the desert", "forever aloe"]
        
        has_coconut = any(brand in text_lower for brand in coconut_brands)
        has_aloe = any(brand in text_lower for brand in aloe_brands)
        
        competing_brands = []
        for brand in coconut_brands + aloe_brands:
            if brand in text_lower:
                competing_brands.append(brand.title())
        
        return {
            "has_coconut_water": "coconut water" in text_lower or has_coconut,
            "has_aloe_vera": "aloe vera" in text_lower or has_aloe,
            "has_competing_brands": len(competing_brands) > 0,
            "competing_brands": competing_brands,
        }
    
    def extract_certifications(self, soup: BeautifulSoup, text: str) -> List[str]:
        """Extract certifications from page."""
        certifications = []
        text_lower = text.lower()
        
        cert_keywords = [
            "FDA", "HACCP", "ISO", "Organic", "Non-GMO", "Kosher", "Halal",
            "USDA", "BRC", "SQF", "GFSI", "Fair Trade"
        ]
        
        for cert in cert_keywords:
            if cert.lower() in text_lower:
                certifications.append(cert)
        
        return certifications
    
    def scrape_partner_page(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Scrape a potential partner's webpage.
        
        Args:
            url: URL to scrape
            
        Returns:
            Dictionary with partner information
        """
        soup = self.fetch_page(url)
        if not soup:
            return None
        
        text = soup.get_text(' ', strip=True)
        
        # Extract basic information
        title_tag = soup.find('title')
        company_name = title_tag.get_text(strip=True) if title_tag else ""
        
        h1_tag = soup.find('h1')
        if h1_tag and not company_name:
            company_name = h1_tag.get_text(strip=True)
        
        # Extract contact info
        contact_info = self.extract_contact_info(soup, text)
        
        # Determine business type
        business_type = self.extract_business_type(soup, text)
        
        # Extract product categories
        product_categories = self.extract_product_categories(soup, text)
        
        # Check for competing products
        competing_info = self.check_competing_products(soup, text)
        
        # Extract certifications
        certifications = self.extract_certifications(soup, text)
        
        # Extract location information
        location_info = self.extract_location_info(text)
        
        # Calculate data quality score
        data_quality = self.calculate_data_quality({
            "company_name": company_name,
            "email": contact_info["email"],
            "phone": contact_info["phone"],
            "address": contact_info["address"],
            "business_type": business_type,
        })
        
        # Build partner record
        partner_data = {
            "partner_id": self.generate_id(url, "PARTNER"),
            "company_name": company_name,
            "business_type": business_type,
            "website_url": url,
            "source_url": url,
            "contact_person": "",
            "email": contact_info["email"],
            "phone": contact_info["phone"],
            "address": contact_info["address"],
            "city": location_info.get("city", ""),
            "state_province": location_info.get("state", ""),
            "country": location_info.get("country", ""),
            "postal_code": "",
            "years_in_business": None,
            "established_year": None,
            "employee_count": None,
            "annual_revenue": "",
            "product_categories": product_categories,
            "has_coconut_water": competing_info["has_coconut_water"],
            "has_aloe_vera": competing_info["has_aloe_vera"],
            "has_tea_products": "Tea" in product_categories,
            "has_competing_brands": competing_info["has_competing_brands"],
            "competing_brands": competing_info["competing_brands"],
            "current_brands": [],
            "distribution_regions": [],
            "export_markets": [],
            "warehouse_locations": [],
            "container_capacity": "",
            "min_order_quantity": "",
            "retail_partners": [],
            "has_major_retail_channels": False,
            "certifications": certifications,
            "import_licenses": [],
            "fit_score": 0.0,
            "priority_level": "Medium",
            "target_brand": self.determine_target_brand(competing_info, product_categories),
            "market_segment": self.determine_market_segment(location_info, business_type),
            "description": text[:500],
            "notes": "",
            "social_media": "",
            "scraped_at": datetime.now(),
            "last_updated": datetime.now(),
            "data_quality_score": data_quality,
            "scraper_version": self.scraper_version,
        }
        
        # Calculate fit score
        partner_data["fit_score"] = self.calculate_fit_score(partner_data)
        partner_data["priority_level"] = self.determine_priority(partner_data["fit_score"])
        
        return partner_data
    
    def extract_location_info(self, text: str) -> Dict[str, str]:
        """Extract location information from text."""
        location = {"city": "", "state": "", "country": ""}
        
        # US states
        us_states = ["CA", "California", "NY", "New York", "TX", "Texas", "FL", "Florida"]
        for state in us_states:
            if state in text:
                location["state"] = state
                location["country"] = "USA"
                break
        
        # Countries
        countries = ["USA", "United States", "Canada", "UK", "United Kingdom", "Germany", "France"]
        for country in countries:
            if country in text:
                location["country"] = country
                break
        
        return location
    
    def calculate_data_quality(self, data: Dict[str, Any]) -> float:
        """Calculate data quality score based on completeness."""
        required_fields = ["company_name", "email", "phone", "address", "business_type"]
        filled_fields = sum(1 for field in required_fields if data.get(field))
        return (filled_fields / len(required_fields)) * 100.0
    
    def determine_target_brand(self, competing_info: Dict, categories: List[str]) -> str:
        """Determine which Babi brand is best fit."""
        if competing_info["has_coconut_water"] and not competing_info["has_competing_brands"]:
            return "KOH"
        elif competing_info["has_aloe_vera"] and not competing_info["has_competing_brands"]:
            return "VIVALOE"
        elif "Tea" in categories:
            return "NOYU"
        else:
            return "KOH,VIVALOE"
    
    def determine_market_segment(self, location: Dict, business_type: str) -> str:
        """Determine market segment for the partner."""
        if location.get("country") == "USA":
            if location.get("state") in ["CA", "California"]:
                if business_type == "HORECA":
                    return "US_HORECA_NORTHERN_CA"
                elif business_type in ["Distributor", "Wholesaler"]:
                    return "US_WAREHOUSE_DISTRIBUTOR"
                else:
                    return "RETAILER_DIRECT"
            else:
                return "US_WAREHOUSE_DISTRIBUTOR"
        else:
            return "INTERNATIONAL_IMPORTER"
    
    def calculate_fit_score(self, partner: Dict[str, Any]) -> float:
        """Calculate fit score based on partner attributes."""
        segment = partner.get("market_segment", "")
        criteria = LEAD_SCORING_CRITERIA.get(segment, {})
        
        score = 0.0
        
        # Apply scoring criteria
        if not partner.get("has_competing_brands", True):
            score += criteria.get("no_competing_coconut_water", 0)
            score += criteria.get("no_competing_aloe_vera", 0)
            score += criteria.get("no_competing_products", 0)
            score += criteria.get("no_competing_brands", 0)
        
        if partner.get("certifications"):
            score += criteria.get("has_certifications", 0)
        
        if partner.get("state_province") in ["CA", "California"]:
            score += criteria.get("distribution_in_california", 0)
            score += criteria.get("near_sacramento", 0)
        
        return min(score, 100.0)
    
    def determine_priority(self, fit_score: float) -> str:
        """Determine priority level based on fit score."""
        if fit_score >= 70:
            return "High"
        elif fit_score >= 40:
            return "Medium"
        else:
            return "Low"
    
    def scrape_urls_distributed(self, urls: List[str], output_table: str = "partners"):
        """
        Scrape URLs in a distributed manner using PySpark.
        
        Args:
            urls: List of URLs to scrape
            output_table: Output table name
        """
        # Create DataFrame from URLs
        urls_df = self.spark.createDataFrame([(url,) for url in urls], ["url"])
        
        # Define UDF for scraping
        def scrape_udf(url: str) -> str:
            """UDF wrapper for scraping."""
            try:
                result = self.scrape_partner_page(url)
                return json.dumps(result) if result else None
            except Exception as e:
                print(f"[ERROR] Scraping {url}: {e}")
                return None
        
        scrape_func = udf(scrape_udf, StringType())
        
        # Apply scraping UDF
        scraped_df = urls_df.withColumn("scraped_data", scrape_func(col("url")))
        
        # Filter out failed scrapes
        scraped_df = scraped_df.filter(col("scraped_data").isNotNull())
        
        # Parse JSON and create structured DataFrame
        # Note: In production, you'd use from_json with the schema
        # For now, we'll save as JSON and process separately
        
        output_path = f"{self.output_path}/{output_table}"
        scraped_df.write.mode("overwrite").json(output_path)
        
        print(f"[SUCCESS] Scraped data saved to {output_path}")
        
        return scraped_df
    
    def save_to_delta_table(self, df: DataFrame, table_name: str, mode: str = "append"):
        """
        Save DataFrame to Delta table.
        
        Args:
            df: DataFrame to save
            table_name: Name of the Delta table
            mode: Write mode (append, overwrite)
        """
        delta_path = f"{self.output_path}/delta/{table_name}"
        
        df.write.format("delta") \
            .mode(mode) \
            .save(delta_path)
        
        # Register as table
        self.spark.sql(f"""
            CREATE TABLE IF NOT EXISTS {table_name}
            USING DELTA
            LOCATION '{delta_path}'
        """)
        
        print(f"[SUCCESS] Data saved to Delta table: {table_name}")


# ============================================================================
# DATABRICKS NOTEBOOK FUNCTIONS
# ============================================================================

def create_scraper_job(spark: SparkSession, target_urls: List[str]):
    """
    Main function to run in Databricks notebook.
    
    Usage in Databricks:
    ```
    target_urls = [
        "https://example-distributor.com",
        "https://example-wholesaler.com",
    ]
    create_scraper_job(spark, target_urls)
    ```
    """
    scraper = BabiSalesIntelligenceScraper(spark)
    
    # Scrape URLs
    results_df = scraper.scrape_urls_distributed(target_urls, output_table="babi_partners_raw")
    
    # Save to Delta table
    # scraper.save_to_delta_table(results_df, "babi_sales_partners")
    
    return results_df


def example_usage():
    """
    Example usage for Databricks notebook.
    Copy this to a Databricks notebook cell.
    """
    # Initialize Spark (already available in Databricks as 'spark')
    # spark = SparkSession.builder.appName("BabiSalesIntelligence").getOrCreate()
    
    # Sample target URLs (replace with actual URLs from research)
    target_urls = [
        "https://www.example-beverage-distributor.com",
        "https://www.example-health-food-wholesaler.com",
        "https://www.example-grocery-chain.com",
    ]
    
    # Create and run scraper
    scraper = BabiSalesIntelligenceScraper(spark)
    results = scraper.scrape_urls_distributed(target_urls)
    
    # Display results
    display(results)


if __name__ == "__main__":
    print("This module is designed to run in Databricks environment.")
    print("Copy the code to a Databricks notebook to execute.")
