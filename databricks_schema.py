"""
Databricks Schema Definition for Babi Sales Intelligence System

This module defines the data schemas for scraping potential business partners
for Babi's beverage brands (KOH Coconut, VIVALOE, NOYU Teas).

Target Markets: North America (US, Canada), Europe
Target Partners: Distributors, Wholesalers, Retailers, HORECA, Importers
"""

from pyspark.sql.types import (
    StructType, StructField, StringType, IntegerType, 
    DoubleType, BooleanType, ArrayType, TimestampType, DateType
)

# ============================================================================
# POTENTIAL PARTNER SCHEMA
# ============================================================================

PARTNER_SCHEMA = StructType([
    # Identification
    StructField("partner_id", StringType(), False),  # Unique identifier (hash of URL + timestamp)
    StructField("company_name", StringType(), True),
    StructField("business_type", StringType(), True),  # Distributor, Wholesaler, Retailer, HORECA, Importer
    StructField("website_url", StringType(), True),
    StructField("source_url", StringType(), True),  # URL where data was scraped from
    
    # Contact Information
    StructField("contact_person", StringType(), True),
    StructField("email", StringType(), True),
    StructField("phone", StringType(), True),
    StructField("address", StringType(), True),
    StructField("city", StringType(), True),
    StructField("state_province", StringType(), True),
    StructField("country", StringType(), True),
    StructField("postal_code", StringType(), True),
    
    # Business Details
    StructField("years_in_business", IntegerType(), True),
    StructField("established_year", IntegerType(), True),
    StructField("employee_count", IntegerType(), True),
    StructField("annual_revenue", StringType(), True),
    
    # Product & Market Fit
    StructField("product_categories", ArrayType(StringType()), True),  # Beverages, Health Foods, etc.
    StructField("has_coconut_water", BooleanType(), True),
    StructField("has_aloe_vera", BooleanType(), True),
    StructField("has_tea_products", BooleanType(), True),
    StructField("has_competing_brands", BooleanType(), True),
    StructField("competing_brands", ArrayType(StringType()), True),
    StructField("current_brands", ArrayType(StringType()), True),
    
    # Distribution Capabilities
    StructField("distribution_regions", ArrayType(StringType()), True),
    StructField("export_markets", ArrayType(StringType()), True),
    StructField("warehouse_locations", ArrayType(StringType()), True),
    StructField("container_capacity", StringType(), True),  # 20ft, 40ft capability
    StructField("min_order_quantity", StringType(), True),
    
    # Retail Partnerships (for distributors)
    StructField("retail_partners", ArrayType(StringType()), True),  # Walmart, 7-11, etc.
    StructField("has_major_retail_channels", BooleanType(), True),
    
    # Certifications & Compliance
    StructField("certifications", ArrayType(StringType()), True),  # FDA, HACCP, Organic, etc.
    StructField("import_licenses", ArrayType(StringType()), True),
    
    # Scoring & Prioritization
    StructField("fit_score", DoubleType(), True),  # 0-100 score based on criteria
    StructField("priority_level", StringType(), True),  # High, Medium, Low
    StructField("target_brand", StringType(), True),  # KOH, VIVALOE, NOYU
    StructField("market_segment", StringType(), True),  # US_Warehouse, US_HORECA, International, etc.
    
    # Additional Info
    StructField("description", StringType(), True),
    StructField("notes", StringType(), True),
    StructField("social_media", StringType(), True),  # JSON string of social links
    
    # Metadata
    StructField("scraped_at", TimestampType(), True),
    StructField("last_updated", TimestampType(), True),
    StructField("data_quality_score", DoubleType(), True),  # Completeness score
    StructField("scraper_version", StringType(), True),
])

# ============================================================================
# COMPETITOR PRODUCT SCHEMA
# ============================================================================

COMPETITOR_PRODUCT_SCHEMA = StructType([
    # Identification
    StructField("product_id", StringType(), False),
    StructField("product_name", StringType(), True),
    StructField("brand", StringType(), True),
    StructField("manufacturer", StringType(), True),
    StructField("product_url", StringType(), True),
    
    # Product Details
    StructField("category", StringType(), True),  # Coconut Water, Aloe Vera, Tea, etc.
    StructField("subcategory", StringType(), True),
    StructField("description", StringType(), True),
    StructField("ingredients", ArrayType(StringType()), True),
    StructField("package_size", StringType(), True),
    StructField("package_type", StringType(), True),  # Can, Bottle, Tetra Pak, etc.
    
    # Pricing
    StructField("retail_price", DoubleType(), True),
    StructField("wholesale_price", DoubleType(), True),
    StructField("currency", StringType(), True),
    StructField("price_per_unit", DoubleType(), True),
    
    # Market Information
    StructField("available_markets", ArrayType(StringType()), True),
    StructField("distributor", StringType(), True),
    StructField("retailer", StringType(), True),
    
    # Product Attributes
    StructField("is_organic", BooleanType(), True),
    StructField("is_non_gmo", BooleanType(), True),
    StructField("certifications", ArrayType(StringType()), True),
    StructField("shelf_life", StringType(), True),
    
    # Competitive Analysis
    StructField("unique_selling_points", ArrayType(StringType()), True),
    StructField("target_demographic", StringType(), True),
    StructField("positioning", StringType(), True),
    
    # Media
    StructField("image_urls", ArrayType(StringType()), True),
    
    # Metadata
    StructField("scraped_at", TimestampType(), True),
    StructField("source_url", StringType(), True),
    StructField("scraper_version", StringType(), True),
])

# ============================================================================
# MARKET INTELLIGENCE SCHEMA
# ============================================================================

MARKET_INTELLIGENCE_SCHEMA = StructType([
    # Identification
    StructField("intelligence_id", StringType(), False),
    StructField("source_url", StringType(), True),
    StructField("source_type", StringType(), True),  # News, Report, Directory, Forum, etc.
    
    # Content
    StructField("title", StringType(), True),
    StructField("content", StringType(), True),
    StructField("summary", StringType(), True),
    
    # Relevance
    StructField("relevant_brand", StringType(), True),  # KOH, VIVALOE, NOYU
    StructField("market_region", StringType(), True),
    StructField("topic_category", StringType(), True),  # Market Trend, Competitor, Regulation, etc.
    StructField("keywords", ArrayType(StringType()), True),
    
    # Entities Mentioned
    StructField("companies_mentioned", ArrayType(StringType()), True),
    StructField("products_mentioned", ArrayType(StringType()), True),
    StructField("locations_mentioned", ArrayType(StringType()), True),
    
    # Metadata
    StructField("published_date", DateType(), True),
    StructField("scraped_at", TimestampType(), True),
    StructField("relevance_score", DoubleType(), True),
])

# ============================================================================
# RETAIL LOCATION SCHEMA (for HORECA and direct sales)
# ============================================================================

RETAIL_LOCATION_SCHEMA = StructType([
    # Identification
    StructField("location_id", StringType(), False),
    StructField("business_name", StringType(), True),
    StructField("chain_name", StringType(), True),  # If part of a chain
    StructField("location_type", StringType(), True),  # Hotel, Restaurant, Cafe, Grocery, Convenience
    
    # Location
    StructField("address", StringType(), True),
    StructField("city", StringType(), True),
    StructField("state_province", StringType(), True),
    StructField("country", StringType(), True),
    StructField("postal_code", StringType(), True),
    StructField("latitude", DoubleType(), True),
    StructField("longitude", DoubleType(), True),
    
    # Contact
    StructField("phone", StringType(), True),
    StructField("email", StringType(), True),
    StructField("website", StringType(), True),
    StructField("contact_person", StringType(), True),
    
    # Business Details
    StructField("cuisine_type", StringType(), True),  # For restaurants
    StructField("star_rating", DoubleType(), True),  # For hotels
    StructField("store_size", StringType(), True),  # Small, Medium, Large
    StructField("customer_traffic", StringType(), True),  # High, Medium, Low
    
    # Opportunity Assessment
    StructField("near_sacramento_warehouse", BooleanType(), True),
    StructField("distance_from_warehouse_km", DoubleType(), True),
    StructField("priority_level", StringType(), True),
    StructField("estimated_volume_potential", StringType(), True),
    
    # Current Beverage Offerings
    StructField("has_health_beverages", BooleanType(), True),
    StructField("current_beverage_brands", ArrayType(StringType()), True),
    
    # Metadata
    StructField("source_url", StringType(), True),
    StructField("scraped_at", TimestampType(), True),
    StructField("data_quality_score", DoubleType(), True),
])

# ============================================================================
# LEAD SCORING CRITERIA
# ============================================================================

LEAD_SCORING_CRITERIA = {
    "US_WAREHOUSE_DISTRIBUTOR": {
        "no_competing_coconut_water": 25,
        "no_competing_aloe_vera": 25,
        "has_major_retail_channels": 20,
        "distribution_in_california": 15,
        "years_in_business_5plus": 10,
        "has_certifications": 5,
    },
    "US_HORECA_NORTHERN_CA": {
        "within_100km_sacramento": 30,
        "high_customer_traffic": 25,
        "no_competing_products": 20,
        "health_conscious_menu": 15,
        "chain_location": 10,
    },
    "INTERNATIONAL_IMPORTER": {
        "container_capacity": 30,
        "has_major_retail_partners": 25,
        "export_experience": 20,
        "target_market_presence": 15,
        "has_import_licenses": 10,
    },
    "RETAILER_DIRECT": {
        "near_sacramento": 25,
        "no_competing_brands": 25,
        "store_size_medium_large": 20,
        "health_food_focus": 20,
        "multiple_locations": 10,
    }
}

# ============================================================================
# TARGET WEBSITES CONFIGURATION
# ============================================================================

TARGET_WEBSITES = {
    "BABI_BRANDS": [
        "https://www.kohcoconut.com/home-usa",
        "https://www.kohcoconutworldwide.com",
        "https://www.vivaloeworldwide.com",
        "https://www.noyuteasworldwide.com",
    ],
    "DISTRIBUTOR_DIRECTORIES": [
        "https://www.thomasnet.com",
        "https://www.alibaba.com",
        "https://www.globalsources.com",
        "https://www.kompass.com",
    ],
    "BEVERAGE_INDUSTRY": [
        "https://www.beverageindustry.com",
        "https://www.beveragedaily.com",
        "https://www.bevnet.com",
    ],
    "RETAIL_DIRECTORIES": [
        "https://www.yelp.com",
        "https://www.google.com/maps",
    ],
    "TRADE_ASSOCIATIONS": [
        "https://www.nationalgrocers.org",
        "https://www.fmi.org",
    ]
}
