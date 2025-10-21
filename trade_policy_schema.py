"""
Trade Policy and Tariff Data Schema for Babi Beverage Products

This schema captures regulatory requirements, tariffs, and trade policies
for KOH Coconut, VIVALOE, and NOYU Teas across different countries.

Focus Areas:
- Ingredient restrictions (coconut water, aloe vera, tea)
- Import tariffs and duties
- Food safety regulations (SPS)
- Technical barriers to trade (TBT)
- Labeling requirements
- Packaging regulations
"""

from pyspark.sql.types import (
    StructType, StructField, StringType, IntegerType, 
    DoubleType, BooleanType, ArrayType, TimestampType, DateType
)

# ============================================================================
# TRADE POLICY SCHEMA
# ============================================================================

TRADE_POLICY_SCHEMA = StructType([
    # Identification
    StructField("policy_id", StringType(), False),
    StructField("source", StringType(), True),  # WTO ePing, USA Trade Online, etc.
    StructField("source_url", StringType(), True),
    StructField("document_id", StringType(), True),  # Official document number
    
    # Country & Region
    StructField("country_code", StringType(), True),  # ISO 3166-1 alpha-2
    StructField("country_name", StringType(), True),
    StructField("region", StringType(), True),  # North America, Europe, Asia, etc.
    
    # Policy Details
    StructField("policy_type", StringType(), True),  # SPS, TBT, Tariff, Import Restriction
    StructField("title", StringType(), True),
    StructField("description", StringType(), True),
    StructField("full_text", StringType(), True),
    
    # Product Relevance
    StructField("product_category", StringType(), True),  # Beverages, Coconut Products, Aloe Vera, Tea
    StructField("hs_code", StringType(), True),  # Harmonized System code
    StructField("hs_description", StringType(), True),
    StructField("relevant_to_koh", BooleanType(), True),
    StructField("relevant_to_vivaloe", BooleanType(), True),
    StructField("relevant_to_noyu", BooleanType(), True),
    
    # Ingredient Restrictions
    StructField("ingredient_restrictions", ArrayType(StringType()), True),
    StructField("banned_ingredients", ArrayType(StringType()), True),
    StructField("restricted_ingredients", ArrayType(StringType()), True),
    StructField("max_allowed_levels", StringType(), True),  # JSON string of limits
    
    # Tariff Information
    StructField("tariff_rate", DoubleType(), True),  # Percentage
    StructField("tariff_type", StringType(), True),  # MFN, Preferential, etc.
    StructField("duty_amount", DoubleType(), True),
    StructField("currency", StringType(), True),
    StructField("unit_of_measure", StringType(), True),
    
    # Regulatory Requirements
    StructField("certification_required", BooleanType(), True),
    StructField("certifications", ArrayType(StringType()), True),
    StructField("labeling_requirements", StringType(), True),
    StructField("packaging_requirements", StringType(), True),
    StructField("testing_requirements", StringType(), True),
    
    # Status & Dates
    StructField("status", StringType(), True),  # Proposed, Active, Expired
    StructField("effective_date", DateType(), True),
    StructField("expiry_date", DateType(), True),
    StructField("notification_date", DateType(), True),
    StructField("comment_deadline", DateType(), True),
    
    # Impact Assessment
    StructField("impact_level", StringType(), True),  # High, Medium, Low
    StructField("compliance_difficulty", StringType(), True),  # Easy, Moderate, Difficult
    StructField("estimated_cost_impact", StringType(), True),
    StructField("action_required", StringType(), True),
    
    # Additional Information
    StructField("contact_point", StringType(), True),
    StructField("related_documents", ArrayType(StringType()), True),
    StructField("keywords", ArrayType(StringType()), True),
    StructField("notes", StringType(), True),
    
    # Metadata
    StructField("scraped_at", TimestampType(), True),
    StructField("last_updated", TimestampType(), True),
    StructField("scraper_version", StringType(), True),
])

# ============================================================================
# TARIFF RATE SCHEMA
# ============================================================================

TARIFF_RATE_SCHEMA = StructType([
    # Identification
    StructField("tariff_id", StringType(), False),
    StructField("country_code", StringType(), True),
    StructField("country_name", StringType(), True),
    
    # Product Classification
    StructField("hs_code", StringType(), True),
    StructField("hs_code_6digit", StringType(), True),
    StructField("hs_code_8digit", StringType(), True),
    StructField("product_description", StringType(), True),
    
    # Tariff Details
    StructField("mfn_rate", DoubleType(), True),  # Most Favored Nation
    StructField("preferential_rate", DoubleType(), True),
    StructField("fta_rate", DoubleType(), True),  # Free Trade Agreement
    StructField("tariff_type", StringType(), True),
    StructField("unit", StringType(), True),
    
    # Additional Duties
    StructField("vat_rate", DoubleType(), True),
    StructField("excise_tax", DoubleType(), True),
    StructField("other_charges", StringType(), True),
    
    # Product Relevance
    StructField("product_type", StringType(), True),  # Coconut Water, Aloe Vera, Tea
    StructField("relevant_brand", StringType(), True),  # KOH, VIVALOE, NOYU
    
    # Metadata
    StructField("source", StringType(), True),
    StructField("source_url", StringType(), True),
    StructField("effective_date", DateType(), True),
    StructField("scraped_at", TimestampType(), True),
])

# ============================================================================
# SPS/TBT NOTIFICATION SCHEMA (WTO ePing)
# ============================================================================

SPS_TBT_NOTIFICATION_SCHEMA = StructType([
    # Identification
    StructField("notification_id", StringType(), False),
    StructField("notification_number", StringType(), True),  # e.g., G/SPS/N/USA/3456
    StructField("notification_type", StringType(), True),  # SPS or TBT
    
    # Country Information
    StructField("notifying_country", StringType(), True),
    StructField("country_code", StringType(), True),
    
    # Notification Details
    StructField("title", StringType(), True),
    StructField("description", StringType(), True),
    StructField("objective", StringType(), True),
    StructField("rationale", StringType(), True),
    
    # Product Coverage
    StructField("products_covered", ArrayType(StringType()), True),
    StructField("hs_codes", ArrayType(StringType()), True),
    StructField("relevant_to_beverages", BooleanType(), True),
    StructField("relevant_to_koh", BooleanType(), True),
    StructField("relevant_to_vivaloe", BooleanType(), True),
    StructField("relevant_to_noyu", BooleanType(), True),
    
    # Regulatory Content
    StructField("proposed_measures", StringType(), True),
    StructField("affected_ingredients", ArrayType(StringType()), True),
    StructField("new_requirements", StringType(), True),
    StructField("changes_from_current", StringType(), True),
    
    # Dates
    StructField("notification_date", DateType(), True),
    StructField("proposed_adoption_date", DateType(), True),
    StructField("final_adoption_date", DateType(), True),
    StructField("comment_deadline", DateType(), True),
    
    # Status
    StructField("status", StringType(), True),  # Draft, Final, Withdrawn
    StructField("comments_received", IntegerType(), True),
    
    # Contact & Documents
    StructField("enquiry_point", StringType(), True),
    StructField("contact_email", StringType(), True),
    StructField("document_links", ArrayType(StringType()), True),
    
    # Metadata
    StructField("source_url", StringType(), True),
    StructField("scraped_at", TimestampType(), True),
])

# ============================================================================
# PRODUCT-SPECIFIC HS CODES
# ============================================================================

BABI_PRODUCT_HS_CODES = {
    "KOH_COCONUT": {
        "primary": "2009.89",  # Coconut water
        "alternatives": ["2009.81", "2202.99"],
        "description": "Coconut water, not concentrated, not containing added sugar",
        "keywords": ["coconut water", "coconut juice", "coco water"]
    },
    
    "VIVALOE": {
        "primary": "2202.99",  # Aloe vera drinks
        "alternatives": ["2106.90", "1302.19"],
        "description": "Aloe vera beverages, non-alcoholic",
        "keywords": ["aloe vera", "aloe drink", "aloe beverage", "aloe juice"]
    },
    
    "NOYU_TEAS": {
        "primary": "2202.10",  # Waters, including mineral and aerated, containing added sugar
        "alternatives": ["0902.30", "2101.20"],
        "description": "Tea-based beverages, ready to drink",
        "keywords": ["tea", "bubble tea", "iced tea", "tea beverage", "functional tea"]
    }
}

# ============================================================================
# TARGET COUNTRIES (Priority Markets)
# ============================================================================

TARGET_COUNTRIES = {
    "HIGH_PRIORITY": [
        {"code": "US", "name": "United States", "region": "North America"},
        {"code": "CA", "name": "Canada", "region": "North America"},
    ],
    
    "MEDIUM_PRIORITY": [
        {"code": "IE", "name": "Ireland", "region": "Europe"},
        {"code": "GB", "name": "United Kingdom", "region": "Europe"},
        {"code": "DE", "name": "Germany", "region": "Europe"},
        {"code": "FR", "name": "France", "region": "Europe"},
    ],
    
    "EXPANSION": [
        {"code": "CN", "name": "China", "region": "Asia"},
        {"code": "HK", "name": "Hong Kong", "region": "Asia"},
        {"code": "KH", "name": "Cambodia", "region": "Asia"},
        {"code": "GU", "name": "Guam", "region": "Pacific"},
    ]
}

# ============================================================================
# INGREDIENT WATCH LIST
# ============================================================================

INGREDIENT_WATCH_LIST = {
    "COCONUT_WATER": [
        "coconut water",
        "coconut juice",
        "coconut extract",
        "preservatives",
        "sugar content",
        "sodium content",
    ],
    
    "ALOE_VERA": [
        "aloe vera",
        "aloe barbadensis",
        "aloe gel",
        "aloin",  # Restricted compound in aloe
        "anthraquinone",  # Restricted in some countries
        "preservatives",
        "artificial aloe",
    ],
    
    "TEA": [
        "tea extract",
        "caffeine",
        "sugar content",
        "artificial flavors",
        "colorants",
        "bubble tea ingredients",
        "tapioca pearls",
    ]
}

# ============================================================================
# DATA SOURCES CONFIGURATION
# ============================================================================

DATA_SOURCES = {
    "USA_TRADE_ONLINE": {
        "name": "U.S. Census Bureau - USA Trade Online",
        "url": "https://usatrade.census.gov/",
        "type": "Tariff & Trade Statistics",
        "priority": "High",
        "data_types": ["tariff_rates", "import_statistics"],
    },
    
    "WTO_EPING": {
        "name": "WTO ePing SPS & TBT Platform",
        "url": "https://epingalert.org/",
        "type": "SPS & TBT Notifications",
        "priority": "High",
        "data_types": ["sps_notifications", "tbt_notifications"],
    },
    
    "WORLD_BANK_WITS": {
        "name": "World Bank WITS (UNCTAD TRAINS)",
        "url": "https://wits.worldbank.org/",
        "type": "Tariff & Non-Tariff Measures",
        "priority": "High",
        "data_types": ["tariff_rates", "ntm_measures"],
    },
    
    "WTO_TARIFF_DATA": {
        "name": "WTO Tariff Download Facility",
        "url": "https://www.wto.org/english/tratop_e/tariffs_e/tariff_data_e.htm",
        "type": "Official Tariff Data",
        "priority": "High",
        "data_types": ["mfn_rates", "bound_rates"],
    }
}
