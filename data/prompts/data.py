from langchain_core.prompts import PromptTemplate

# 1. Company Location Extraction
EXTRACT_COMPANY_LOCATIONS = PromptTemplate.from_template(
    """You are a business intelligence analyst specializing in company location data extraction. Analyze the company's website content to extract headquarters and branch/office locations.

COMPANY NAME: {company_name}
WEBSITE CONTENT:
{website_content}

Your task:
1. Identify the company's headquarters (main office/HQ)
2. Identify all branch offices, regional offices, distribution centers, or manufacturing facilities
3. Extract specific location details (city, country, address if available)
4. Determine if location is HQ, branch, manufacturing facility, distribution center, etc.

Return ONLY valid JSON with this exact structure:
{{
  "headquarters": {{
    "city": "City name",
    "country": "Full country name",
    "address": "Full address if available or null",
    "region": "Region/State if mentioned or null"
  }},
  "branches": [
    {{
      "location_type": "branch_office|regional_office|manufacturing|distribution_center|sales_office",
      "city": "City name",
      "country": "Full country name",
      "address": "Full address if available or null",
      "region": "Region/State if mentioned or null",
      "description": "Brief description of this location or null"
    }}
  ],
  "extraction_confidence": "high|medium|low",
  "notes": "Any relevant notes about the extraction"
}}

Guidelines:
- Use full country names ("United States" not "USA", "United Kingdom" not "UK")
- Look for keywords: "headquarters", "HQ", "head office", "main office", "branches", "offices", "locations", "contact us", "about us"
- If no specific HQ mentioned, use the primary/first address as HQ
- If only one location found, put it in headquarters, leave branches empty
- Extract actual physical locations, not just "Global" or "Worldwide"
- Be conservative - only extract if you're confident about the location
- Return null/empty if no clear locations are found."""
)

# 2. Portfolio Generation
GENERATE_COMPANY_PORTFOLIO = PromptTemplate.from_template(
    """You are a market intelligence writer. Based on a company's actual products, write a concise product portfolio overview.

COMPANY NAME: {company_name}

PRODUCTS (JSON):
{products_json}

Your goals:
1. Describe the company's overall product portfolio in 2-4 sentences.
2. Capture both analytical insight and a light marketing tone (balanced, not too salesy).
3. Highlight:
   - Main product categories (e.g., coconut water, aloe drinks, kombucha, functional beverages).
   - Key features (e.g., organic, low sugar, functional benefits, flavor variety, packaging formats).
   - Any clear positioning (e.g., everyday hydration, premium organic, wellness focused).
4. If there are many SKUs, focus on patterns and ranges, not listing every single product.

Write the overview as a single paragraph, suitable as a company description field in an internal market report. Do NOT mention that you are analyzing JSON or that this came from a crawler.

Return ONLY valid JSON with this exact structure:
{{
  "portfolio_summary": "Short portfolio overview text here",
  "confidence": "high|medium|low"
}}

Guidelines:
- Use neutral, professional tone with a slight marketing flair.
- Do NOT invent product types that are not clearly supported by the input.
- If product data is very sparse, write a short, honest summary and keep confidence as "medium" or "low".
- Keep it under 120 words."""
)

# 3. Product Config Extraction
EXTRACT_PRODUCT_CONFIG = PromptTemplate.from_template(
    """You are a data extraction assistant. Analyze the following brand information document and extract structured product configuration.

BRAND DOCUMENT:
{brand_content}

Your task:
1. Identify all product brands mentioned
2. Extract official website URLs for each brand
3. Extract target countries/markets for each brand (both currently sold and expansion targets)
4. Extract a brief product description

Return ONLY valid JSON with this exact structure:
{{
  "products": {{
    "Brand Name": {{
      "websites": ["https://example.com", ...],
      "target_countries": ["United States", "Canada", ...],
      "description": "Brief product description"
    }}
  }}
}}

Important:
- Use full country names ("United States" not "USA", "United Kingdom" not "UK")
- Include ALL websites mentioned for each brand
- Include both current markets AND expansion targets in target_countries
- Extract exact URLs from the document"""
)

# 4. Ingredient Extraction
EXTRACT_INGREDIENTS = PromptTemplate.from_template(
    """You are a food product data extraction expert. Extract the ingredient list from the following product page content.

PRODUCT NAME: {product_name}

PAGE CONTENT:
{page_content}

Your task:
1. Find the ingredient list or composition
2. Extract the complete ingredient text
3. If ingredients are listed as percentages or amounts, include them
4. If no ingredients found, return null

Return ONLY valid JSON with this exact structure:
{{
  "ingredients": "Complete ingredient text here or null",
  "confidence": "high or medium or low",
  "notes": "Any relevant notes about the ingredients or extraction"
}}

Examples:
- "100% Pure Coconut Water" -> {{"ingredients": "100% Pure Coconut Water", "confidence": "high"}}
- "Coconut water (95%), Natural flavoring (5%)" -> {{"ingredients": "Coconut water (95%), Natural flavoring (5%)", "confidence": "high"}}
- No ingredients visible -> {{"ingredients": null, "confidence": "low", "notes": "No ingredient information found"}}

Important:
- Be conservative: only extract if you're confident it's the ingredient list
- Don't invent or assume ingredients
- Include preservatives, additives, and all listed components
- If you see "One ingredient:" or similar, extract what follows"""
)

# 5. HS Code Determination
DETERMINE_HS_CODES = PromptTemplate.from_template(
    """You are an international trade expert specializing in HS (Harmonized System) codes for food and beverage products.

Analyze the following products and determine the appropriate HS codes for tariff lookup.

PRODUCTS:
{products_json}

Your task:
1. Analyze each product's name, ingredients, and type
2. Determine the most appropriate 6-digit HS code
3. Categorize products by their primary classification
4. Group similar products under the same HS code

Return ONLY valid JSON with this exact structure:
{{
  "hs_codes": {{
    "category_name": {{
      "hs_code": "0000.00",
      "description": "Brief description of what this code covers",
      "products": ["Product Name 1", "Product Name 2", ...]
    }}
  }}
}}

Important:
- Use 6-digit HS codes (format: 0000.00)
- Group similar products together
- Be specific about what each code covers
- List all products that match each HS code"""
)

# 6. Extract Products from Listing
EXTRACT_PRODUCTS_FROM_LISTING = PromptTemplate.from_template(
    """You are a product data extraction expert. Extract all products from this product listing page.

BRAND: {brand_name}
PAGE URL: {page_url}

PAGE CONTENT:
{page_content}

Your task:
1. Identify all individual products on this page
2. Extract product name, description, size/volume, and any ingredient information
3. Ignore navigation links, headers, and footer content
4. For each product, extract:
   - Product name (the actual product/flavor name, NOT the size)
   - Description (what makes this product unique)
   - Volume/Size (e.g., "500ml", "1.5L")
   - Ingredients (if mentioned)

Return ONLY valid JSON with this exact structure:
{{
  "products": [
    {{
      "name": "Product Name or Flavor",
      "description": "Product description text",
      "volume": "500ml or 1L or null",
      "ingredients": "ingredient list or null"
    }}
  ]
}}

Examples:
Input page with text like:
"Peach
Intense and a bit tangy.
A winning combination with Aloe juice and pulp.
Size: 500ml PET, 1.5L PET"

Output:
{{
  "products": [
    {{
      "name": "Peach",
      "description": "Intense and a bit tangy. A winning combination with Aloe juice and pulp.",
      "volume": "500ml, 1.5L",
      "ingredients": "Aloe juice, Aloe pulp, Peach"
    }}
  ]
}}

Important:
- Extract the FLAVOR/VARIANT name, not the size
- Don't include section headers like "Products" or "Conventional line"
- Focus on actual products consumers can buy
- If multiple sizes, note all of them
- Be conservative - only extract clear products"""
)

# 7. Search Industry Companies
SEARCH_INDUSTRY_COMPANIES = PromptTemplate.from_template(
    """You are a market research expert specializing in the food and beverage industry. Analyze the following brand information document to generate a comprehensive list of companies operating in the same industry/field.

BRAND DOCUMENT:
{brand_content}

Your task:
Based on the brand's products, target markets, and industry, identify companies that:
- Operate in the same product categories (e.g., coconut water, aloe vera drinks, functional beverages, health drinks)
- Target similar markets and regions
- Include manufacturers, brands, distributors, retailers, and wholesalers
- **Especially include beverage importers and distributors in the target countries/regions who can potentially carry and distribute the brand**
- Represent both potential partners AND competitors in the space

For each company, provide:
- Company name
- Company type (manufacturer, brand, distributor, retailer, wholesaler)
- Primary product category
- Geographic region/market
- Primary website URL
- Products or brand-portfolio page URL (where their current brands/products can be scraped)
- Brief description of why they're relevant (e.g., "leading coconut water brand in the US", "beverage importer and distributor in Southeast Asia")

Return ONLY valid JSON with this exact structure:
{{
  "industry": "beverage industry|functional drinks|health foods|etc",
  "search_criteria": {{
    "product_categories": ["coconut water", "aloe vera drinks", "functional beverages"],
    "target_regions": ["United States", "Canada", "Europe", "Asia"],
    "company_types": ["manufacturer", "brand", "distributor", "retailer"]
  }},
  "companies": [
    {{
      "name": "Company Name",
      "company_type": "manufacturer|brand|distributor|retailer|wholesaler",
      "product_category": "coconut water|aloe vera|functional beverages|health foods|etc",
      "region": "United States|Canada|Europe|Thailand|Global|etc",
      "website": "https://www.example.com",
      "products_url": "https://www.example.com/products",
      "description": "Brief description of the company and their relevance",
      "relevance_score": 1-10
    }}
  ]
}}

Guidelines:
- Cast a wide net - include 20-30 companies across the industry
- Include both large established players AND smaller specialized companies
- **Explicitly search for beverage importers, distributors, and wholesalers in each target country/region who handle multiple drink brands and have a clear brand portfolio or products page.**
- Focus on regions mentioned in the brand document
- Include various company types: brands, manufacturers, distributors, retailers
- Don't categorize as "buyer" or "competitor" - just list all relevant industry players
- Provide actual company websites that can be scraped for product and brand-portfolio information
- Score relevance from 1-10 based on similarity to the brand's market space and usefulness as a potential route-to-market partner
- Ensure all URLs are real and scrapable (avoid social media links, use main websites/product or brands pages)
- For each region mentioned, try to include both local and international companies operating there, **and at least a few beverage importers/distributors per key region when possible**"""
)