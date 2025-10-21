-- Babi Trade Policy System - Seed Data
-- Version: 1.0.0

-- ============================================================================
-- USER ROLES
-- ============================================================================

INSERT INTO user_roles (role_name, display_name, can_view_policies, can_view_tariffs, can_export_data, can_manage_users, can_trigger_sync, description) VALUES
('admin', 'Administrator', true, true, true, true, true, 'Full system access including user management'),
('user', 'Regular User', true, true, true, false, false, 'Can view and export data'),
('viewer', 'Viewer', true, true, false, false, false, 'Read-only access to policies and tariffs');

-- ============================================================================
-- DEFAULT ADMIN USER
-- ============================================================================

-- Password: Admin123! (CHANGE THIS IN PRODUCTION!)
-- Hash generated with bcrypt
INSERT INTO users (email, password_hash, full_name, role_id, is_active, email_verified) VALUES
('admin@babi.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYIxF6q4Ry6', 'System Administrator', 1, true, true);

-- ============================================================================
-- COUNTRIES
-- ============================================================================

INSERT INTO countries (code, name, region, priority) VALUES
-- High Priority (Existing Markets + Sacramento Warehouse)
('US', 'United States', 'North America', 'High'),
('CA', 'Canada', 'North America', 'High'),

-- Medium Priority (European Markets)
('IE', 'Ireland', 'Europe', 'Medium'),
('GB', 'United Kingdom', 'Europe', 'Medium'),
('DE', 'Germany', 'Europe', 'Medium'),
('FR', 'France', 'Europe', 'Medium'),
('NL', 'Netherlands', 'Europe', 'Medium'),
('BE', 'Belgium', 'Europe', 'Medium'),
('ES', 'Spain', 'Europe', 'Medium'),
('IT', 'Italy', 'Europe', 'Medium'),

-- Expansion Markets (Existing Presence)
('CN', 'China', 'Asia', 'Medium'),
('HK', 'Hong Kong', 'Asia', 'Medium'),
('KH', 'Cambodia', 'Asia', 'Low'),
('GU', 'Guam', 'Pacific', 'Low'),

-- Additional Markets
('TW', 'Taiwan', 'Asia', 'Low'),
('JP', 'Japan', 'Asia', 'Low'),
('KR', 'South Korea', 'Asia', 'Low'),
('SG', 'Singapore', 'Asia', 'Low'),
('AU', 'Australia', 'Pacific', 'Low'),
('NZ', 'New Zealand', 'Pacific', 'Low'),
('MX', 'Mexico', 'North America', 'Low');

-- ============================================================================
-- PRODUCTS (Babi's Beverage Brands)
-- ============================================================================

INSERT INTO products (name, brand_code, hs_code_primary, hs_code_alternatives, description, keywords, official_website, is_active) VALUES
(
    'KOH Coconut',
    'KOH',
    '2009.89',
    ARRAY['2009.81', '2202.99'],
    'Truly 100% coconut water from Thailand. Has a very strong position in the coconut water market in Taiwan Market.',
    ARRAY['coconut water', 'coconut juice', 'coco water', 'coconut drink'],
    'https://www.kohcoconutworldwide.com',
    true
),
(
    'VIVALOE',
    'VIVALOE',
    '2202.99',
    ARRAY['2106.90', '1302.19'],
    'Great tasting Aloe Vera drinks with real Aloe Vera (plant), unlike many competitors that use artificial Aloe vera or powder.',
    ARRAY['aloe vera', 'aloe drink', 'aloe beverage', 'aloe juice'],
    'https://www.vivaloeworldwide.com',
    true
),
(
    'NOYU Teas',
    'NOYU',
    '2202.10',
    ARRAY['0902.30', '2101.20'],
    'Functional teas including Taiwan bubble tea targeted towards western consumers.',
    ARRAY['tea', 'bubble tea', 'iced tea', 'tea beverage', 'functional tea', 'boba tea'],
    'https://www.noyuteasworldwide.com',
    true
);

-- ============================================================================
-- HS CODES
-- ============================================================================

INSERT INTO hs_codes (code, description, product_id) VALUES
-- KOH Coconut
('2009.89', 'Coconut water, not concentrated, not containing added sugar', 1),
('2009.81', 'Coconut juice, not concentrated', 1),
('2202.99', 'Non-alcoholic beverages (coconut water)', 1),

-- VIVALOE
('2202.99', 'Aloe vera beverages, non-alcoholic', 2),
('2106.90', 'Food preparations containing aloe vera', 2),
('1302.19', 'Aloe vera extracts', 2),

-- NOYU Teas
('2202.10', 'Waters, including mineral and aerated, containing added sugar (tea-based)', 3),
('0902.30', 'Black tea (fermented) in immediate packings', 3),
('2101.20', 'Extracts, essences and concentrates of tea', 3);

-- ============================================================================
-- SYSTEM SETTINGS
-- ============================================================================

INSERT INTO system_settings (key, value, description) VALUES
('databricks_sync_enabled', 'true', 'Enable automatic data sync from Databricks'),
('databricks_sync_interval_hours', '24', 'Hours between automatic syncs'),
('max_export_records', '10000', 'Maximum records allowed in single export'),
('session_timeout_minutes', '60', 'User session timeout in minutes'),
('password_min_length', '8', 'Minimum password length'),
('require_email_verification', 'false', 'Require email verification for new users');

-- ============================================================================
-- SAMPLE POLICY NOTIFICATIONS (for testing)
-- ============================================================================

INSERT INTO policy_notifications (
    notification_id, notification_number, notification_type, country_id,
    title, description, relevant_to_koh, relevant_to_vivaloe, relevant_to_noyu,
    affected_ingredients, notification_date, comment_deadline, status, source_url
) VALUES
(
    'EPING_US_001',
    'G/SPS/N/USA/3456',
    'SPS',
    (SELECT id FROM countries WHERE code = 'US'),
    'Proposed Rule on Coconut Water Labeling Requirements',
    'FDA proposes new labeling requirements for coconut water products including mandatory disclosure of added sugars and preservatives.',
    true,
    false,
    false,
    ARRAY['preservatives', 'added sugar'],
    '2025-01-15',
    '2025-03-15',
    'Active',
    'https://epingalert.org/en/Search/Index'
),
(
    'EPING_EU_001',
    'G/TBT/N/EU/987',
    'TBT',
    (SELECT id FROM countries WHERE code = 'DE'),
    'New Packaging Requirements for Beverage Products',
    'EU proposes new recyclable packaging requirements for all beverage products sold in the European market.',
    true,
    true,
    true,
    ARRAY['packaging materials'],
    '2025-02-01',
    '2025-04-01',
    'Active',
    'https://epingalert.org/en/Search/Index'
),
(
    'EPING_CA_001',
    'G/SPS/N/CAN/1234',
    'SPS',
    (SELECT id FROM countries WHERE code = 'CA'),
    'Aloe Vera Content Restrictions',
    'Health Canada proposes maximum limits for aloin content in aloe vera beverages.',
    false,
    true,
    false,
    ARRAY['aloin', 'aloe vera', 'anthraquinone'],
    '2025-01-20',
    '2025-03-20',
    'Active',
    'https://epingalert.org/en/Search/Index'
);

-- ============================================================================
-- SAMPLE TARIFF RATES (for testing)
-- ============================================================================

INSERT INTO tariff_rates (
    tariff_id, country_id, product_id, hs_code, hs_code_6digit,
    mfn_rate, preferential_rate, vat_rate, source, effective_date
) VALUES
-- United States
(
    'TARIFF_US_KOH',
    (SELECT id FROM countries WHERE code = 'US'),
    (SELECT id FROM products WHERE brand_code = 'KOH'),
    '2009.89',
    '200989',
    0.0, -- US has 0% tariff on coconut water
    0.0,
    0.0, -- No federal VAT in US
    'USA Trade Online',
    '2025-01-01'
),
(
    'TARIFF_US_VIVALOE',
    (SELECT id FROM countries WHERE code = 'US'),
    (SELECT id FROM products WHERE brand_code = 'VIVALOE'),
    '2202.99',
    '220299',
    0.0,
    0.0,
    0.0,
    'USA Trade Online',
    '2025-01-01'
),

-- Canada
(
    'TARIFF_CA_KOH',
    (SELECT id FROM countries WHERE code = 'CA'),
    (SELECT id FROM products WHERE brand_code = 'KOH'),
    '2009.89',
    '200989',
    6.5,
    0.0, -- USMCA preferential
    5.0, -- GST
    'World Bank WITS',
    '2025-01-01'
),
(
    'TARIFF_CA_VIVALOE',
    (SELECT id FROM countries WHERE code = 'CA'),
    (SELECT id FROM products WHERE brand_code = 'VIVALOE'),
    '2202.99',
    '220299',
    11.0,
    0.0,
    5.0,
    'World Bank WITS',
    '2025-01-01'
),

-- European Union (Germany as example)
(
    'TARIFF_DE_KOH',
    (SELECT id FROM countries WHERE code = 'DE'),
    (SELECT id FROM products WHERE brand_code = 'KOH'),
    '2009.89',
    '200989',
    9.6,
    0.0,
    19.0, -- German VAT
    'WTO Tariff Data',
    '2025-01-01'
),
(
    'TARIFF_DE_VIVALOE',
    (SELECT id FROM countries WHERE code = 'DE'),
    (SELECT id FROM products WHERE brand_code = 'VIVALOE'),
    '2202.99',
    '220299',
    9.6,
    0.0,
    19.0,
    'WTO Tariff Data',
    '2025-01-01'
);

-- ============================================================================
-- SAMPLE ACTIVITY LOG
-- ============================================================================

INSERT INTO activity_logs (user_id, action, resource, details, ip_address) VALUES
(1, 'login', 'auth', '{"success": true}', '127.0.0.1'),
(1, 'view_policies', 'policies', '{"filter": "country=US"}', '127.0.0.1');

-- ============================================================================
-- VERIFICATION QUERIES
-- ============================================================================

-- Verify data was inserted
DO $$
BEGIN
    RAISE NOTICE 'Seed data inserted successfully!';
    RAISE NOTICE 'User Roles: %', (SELECT COUNT(*) FROM user_roles);
    RAISE NOTICE 'Users: %', (SELECT COUNT(*) FROM users);
    RAISE NOTICE 'Countries: %', (SELECT COUNT(*) FROM countries);
    RAISE NOTICE 'Products: %', (SELECT COUNT(*) FROM products);
    RAISE NOTICE 'HS Codes: %', (SELECT COUNT(*) FROM hs_codes);
    RAISE NOTICE 'Policy Notifications: %', (SELECT COUNT(*) FROM policy_notifications);
    RAISE NOTICE 'Tariff Rates: %', (SELECT COUNT(*) FROM tariff_rates);
    RAISE NOTICE '';
    RAISE NOTICE 'Default Admin Credentials:';
    RAISE NOTICE 'Email: admin@babi.com';
    RAISE NOTICE 'Password: Admin123!';
    RAISE NOTICE 'IMPORTANT: Change the admin password immediately!';
END $$;
