"""
Target URLs Configuration for Babi Sales Intelligence Scraper

This file contains curated lists of target websites to scrape for potential
business partners across different categories and regions.

Update this file regularly as new targets are identified.
"""

# ============================================================================
# DISTRIBUTOR & WHOLESALER DIRECTORIES
# ============================================================================

DISTRIBUTOR_DIRECTORIES = {
    "ThomasNet": {
        "base_url": "https://www.thomasnet.com",
        "search_urls": [
            "https://www.thomasnet.com/browse/beverage-distributors/",
            "https://www.thomasnet.com/browse/food-beverage-wholesalers/",
            "https://www.thomasnet.com/browse/coconut-water-distributors/",
            "https://www.thomasnet.com/browse/aloe-vera-distributors/",
        ],
        "priority": "High",
        "notes": "Major B2B directory, good for US distributors"
    },
    
    "Kompass": {
        "base_url": "https://us.kompass.com",
        "search_urls": [
            "https://us.kompass.com/a/beverage-distributors/",
            "https://us.kompass.com/a/food-beverage-wholesalers/",
        ],
        "priority": "High",
        "notes": "International directory, good for importers"
    },
    
    "Alibaba": {
        "base_url": "https://www.alibaba.com",
        "search_urls": [
            "https://www.alibaba.com/trade/search?SearchText=coconut+water+distributor",
            "https://www.alibaba.com/trade/search?SearchText=aloe+vera+distributor",
            "https://www.alibaba.com/trade/search?SearchText=beverage+importer",
        ],
        "priority": "Medium",
        "notes": "Good for international importers, verify legitimacy"
    },
}

# ============================================================================
# BEVERAGE INDUSTRY SPECIFIC
# ============================================================================

BEVERAGE_INDUSTRY_SITES = {
    "BevNET": {
        "base_url": "https://www.bevnet.com",
        "search_urls": [
            "https://www.bevnet.com/buyers-guide/distributors/",
            "https://www.bevnet.com/buyers-guide/importers/",
        ],
        "priority": "High",
        "notes": "Leading beverage industry resource"
    },
    
    "Beverage Industry": {
        "base_url": "https://www.beverageindustry.com",
        "search_urls": [
            "https://www.beverageindustry.com/directories/distributors",
        ],
        "priority": "High",
        "notes": "Industry publication with distributor directory"
    },
}

# ============================================================================
# REGIONAL DISTRIBUTORS - CALIFORNIA (Sacramento Warehouse)
# ============================================================================

CALIFORNIA_DISTRIBUTORS = [
    # Northern California specific
    "https://www.unitednaturalfoods.com",  # UNFI - major natural foods distributor
    "https://www.kehefoods.com",  # KeHE - health & specialty distributor
    "https://www.chefdepot.com",  # Chef's Warehouse - HORECA distributor
    "https://www.sysco.com",  # Sysco - foodservice distributor
    "https://www.usfoodservice.com",  # US Foods - foodservice
    
    # Regional distributors
    "https://www.veritable.com",  # Veritable Vegetable - Bay Area
    "https://www.rainbowgrocery.coop",  # Rainbow Grocery - San Francisco
    "https://www.berkeleynaturalfood.com",  # Berkeley Natural Foods
]

# ============================================================================
# NATIONAL DISTRIBUTORS - USA
# ============================================================================

US_NATIONAL_DISTRIBUTORS = [
    "https://www.unitednaturalfoods.com",  # UNFI
    "https://www.kehefoods.com",  # KeHE
    "https://www.dotfoods.com",  # Dot Foods
    "https://www.sysco.com",  # Sysco
    "https://www.usfoodservice.com",  # US Foods
    "https://www.performancefoodgroup.com",  # Performance Food Group
    "https://www.gfs.com",  # Gordon Food Service
    "https://www.shamrockfoods.com",  # Shamrock Foods
]

# ============================================================================
# CANADIAN DISTRIBUTORS & IMPORTERS
# ============================================================================

CANADIAN_DISTRIBUTORS = [
    # National
    "https://www.sysco.ca",  # Sysco Canada
    "https://www.gfs.ca",  # Gordon Food Service Canada
    "https://www.loblaw.ca",  # Loblaw Companies
    
    # Regional - Eastern Canada (Montreal area - existing VIVALOE market)
    "https://www.metro.ca",  # Metro Inc.
    "https://www.sobeys.com",  # Sobeys
    
    # Western Canada (expansion target)
    "https://www.saveonfoods.com",  # Save-On-Foods (BC)
    "https://www.cooperators.ca",  # Federated Co-operatives (Western Canada)
]

# ============================================================================
# EUROPEAN DISTRIBUTORS & IMPORTERS
# ============================================================================

EUROPEAN_DISTRIBUTORS = {
    "UK": [
        "https://www.booker.co.uk",  # Booker Group
        "https://www.bidfood.co.uk",  # Bidfood UK
        "https://www.brakes.co.uk",  # Brakes
    ],
    
    "Germany": [
        "https://www.metro.de",  # Metro AG
        "https://www.transgourmet.de",  # Transgourmet
    ],
    
    "France": [
        "https://www.metro.fr",  # Metro France
        "https://www.promocash.com",  # Promocash
    ],
    
    "Ireland": [
        "https://www.musgravegroup.ie",  # Musgrave Group (existing KOH market)
        "https://www.bwg.ie",  # BWG Foods
    ],
}

# ============================================================================
# RETAIL CHAINS - DIRECT SALES TARGETS
# ============================================================================

RETAIL_CHAINS = {
    "Natural/Organic Focused": [
        "https://www.wholefoodsmarket.com",  # Whole Foods
        "https://www.traderjoes.com",  # Trader Joe's
        "https://www.sprouts.com",  # Sprouts Farmers Market
        "https://www.naturalfoodscoop.com",  # Natural Foods Co-ops
    ],
    
    "Conventional Grocery": [
        "https://www.safeway.com",  # Safeway (strong in Northern CA)
        "https://www.raleys.com",  # Raley's (Sacramento-based!)
        "https://www.nuggetmarket.com",  # Nugget Markets (Northern CA)
        "https://www.savemart.com",  # Save Mart (Northern CA)
    ],
    
    "Convenience Stores": [
        "https://www.7-eleven.com",  # 7-Eleven
        "https://www.ampm.com",  # ampm
        "https://www.circlek.com",  # Circle K
    ],
}

# ============================================================================
# HORECA - NORTHERN CALIFORNIA
# ============================================================================

HORECA_TARGETS = {
    "Hotel Groups": [
        "https://www.marriott.com",  # Marriott
        "https://www.hilton.com",  # Hilton
        "https://www.hyatt.com",  # Hyatt
        "https://www.ihg.com",  # IHG
    ],
    
    "Restaurant Groups": [
        # Search on Yelp/Google Maps for:
        # - Health-focused restaurants in Sacramento, SF Bay Area
        # - Hotel restaurants
        # - Cafes and juice bars
    ],
    
    "Foodservice Distributors": [
        "https://www.sysco.com",  # Sysco
        "https://www.usfoodservice.com",  # US Foods
        "https://www.chefdepot.com",  # Chef's Warehouse
    ],
}

# ============================================================================
# SEARCH QUERIES FOR GOOGLE/YELP SCRAPING
# ============================================================================

SEARCH_QUERIES = {
    "Distributors_US": [
        "beverage distributor California",
        "health food wholesaler Sacramento",
        "natural beverage distributor USA",
        "coconut water distributor",
        "aloe vera beverage distributor",
    ],
    
    "Distributors_Canada": [
        "beverage distributor Montreal",
        "health food importer Vancouver",
        "natural beverage distributor Toronto",
    ],
    
    "Retailers_NorCal": [
        "natural grocery store Sacramento",
        "health food store San Francisco",
        "organic grocery Northern California",
    ],
    
    "HORECA_NorCal": [
        "hotels Sacramento",
        "health restaurants San Francisco",
        "juice bar Sacramento",
        "cafe Bay Area",
    ],
}

# ============================================================================
# COMPETITOR ANALYSIS TARGETS
# ============================================================================

COMPETITOR_WEBSITES = {
    "Coconut Water Brands": [
        "https://www.vitacoco.com",  # Vita Coco
        "https://www.zico.com",  # Zico
        "https://www.harmlessharvest.com",  # Harmless Harvest
        "https://www.c2ococonutwater.com",  # C2O
    ],
    
    "Aloe Vera Brands": [
        "https://www.okf.com",  # OKF
        "https://www.aloeglow.com",  # Aloe Gloe
        "https://www.lilyofthedesert.com",  # Lily of the Desert
    ],
}

# ============================================================================
# INDUSTRY ASSOCIATIONS & TRADE SHOWS
# ============================================================================

INDUSTRY_ASSOCIATIONS = [
    "https://www.nationalgrocers.org",  # National Grocers Association
    "https://www.fmi.org",  # Food Marketing Institute
    "https://www.iddba.org",  # International Dairy Deli Bakery Association
    "https://www.specialtyfood.com",  # Specialty Food Association
]

TRADE_SHOWS = [
    "https://www.expowest.com",  # Natural Products Expo West
    "https://www.fancyfoodshows.com",  # Fancy Food Show
    "https://www.ift.org",  # IFT Food Expo
]

# ============================================================================
# HELPER FUNCTION TO GET ALL URLs
# ============================================================================

def get_all_target_urls():
    """Compile all target URLs into a single list."""
    urls = []
    
    # Add distributor directories
    for directory in DISTRIBUTOR_DIRECTORIES.values():
        urls.extend(directory.get("search_urls", []))
    
    # Add beverage industry sites
    for site in BEVERAGE_INDUSTRY_SITES.values():
        urls.extend(site.get("search_urls", []))
    
    # Add regional distributors
    urls.extend(CALIFORNIA_DISTRIBUTORS)
    urls.extend(US_NATIONAL_DISTRIBUTORS)
    urls.extend(CANADIAN_DISTRIBUTORS)
    
    # Add European distributors
    for country_urls in EUROPEAN_DISTRIBUTORS.values():
        urls.extend(country_urls)
    
    # Add retail chains
    for category_urls in RETAIL_CHAINS.values():
        urls.extend(category_urls)
    
    # Remove duplicates
    urls = list(set(urls))
    
    return urls


def get_priority_urls():
    """Get high-priority URLs for initial scraping."""
    priority_urls = []
    
    # California distributors (highest priority - warehouse proximity)
    priority_urls.extend(CALIFORNIA_DISTRIBUTORS)
    
    # Major US distributors
    priority_urls.extend([
        "https://www.unitednaturalfoods.com",
        "https://www.kehefoods.com",
        "https://www.dotfoods.com",
    ])
    
    # Canadian distributors (existing VIVALOE market)
    priority_urls.extend([
        "https://www.sysco.ca",
        "https://www.metro.ca",
        "https://www.sobeys.com",
    ])
    
    return list(set(priority_urls))


if __name__ == "__main__":
    all_urls = get_all_target_urls()
    priority_urls = get_priority_urls()
    
    print(f"Total target URLs: {len(all_urls)}")
    print(f"Priority URLs: {len(priority_urls)}")
    print("\nPriority URLs:")
    for url in priority_urls[:10]:
        print(f"  - {url}")
