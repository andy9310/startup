-- Babi Trade Policy System - PostgreSQL Database Schema
-- Version: 1.0.0
-- Created: October 2025

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- USERS & AUTHENTICATION
-- ============================================================================

-- User roles definition
CREATE TABLE user_roles (
    id SERIAL PRIMARY KEY,
    role_name VARCHAR(50) UNIQUE NOT NULL,
    display_name VARCHAR(100),
    can_view_policies BOOLEAN DEFAULT true,
    can_view_tariffs BOOLEAN DEFAULT true,
    can_export_data BOOLEAN DEFAULT false,
    can_manage_users BOOLEAN DEFAULT false,
    can_trigger_sync BOOLEAN DEFAULT false,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    uuid UUID DEFAULT uuid_generate_v4() UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    role_id INTEGER REFERENCES user_roles(id) DEFAULT 2, -- Default to 'user' role
    is_active BOOLEAN DEFAULT true,
    email_verified BOOLEAN DEFAULT false,
    last_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT email_format CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$')
);

-- User sessions (for token management)
CREATE TABLE user_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    token_jti VARCHAR(255) UNIQUE NOT NULL, -- JWT ID
    refresh_token VARCHAR(255) UNIQUE,
    ip_address VARCHAR(50),
    user_agent TEXT,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- REFERENCE DATA
-- ============================================================================

-- Countries
CREATE TABLE countries (
    id SERIAL PRIMARY KEY,
    code VARCHAR(3) UNIQUE NOT NULL, -- ISO 3166-1 alpha-2
    name VARCHAR(255) NOT NULL,
    region VARCHAR(100), -- North America, Europe, Asia, etc.
    priority VARCHAR(50) DEFAULT 'Low', -- High, Medium, Low
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Products (Babi's beverage brands)
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL, -- KOH Coconut, VIVALOE, NOYU Teas
    brand_code VARCHAR(50) UNIQUE NOT NULL, -- KOH, VIVALOE, NOYU
    hs_code_primary VARCHAR(20),
    hs_code_alternatives TEXT[], -- Array of alternative HS codes
    description TEXT,
    keywords TEXT[], -- Array of keywords for matching
    official_website VARCHAR(500),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- HS Codes (Harmonized System)
CREATE TABLE hs_codes (
    id SERIAL PRIMARY KEY,
    code VARCHAR(20) UNIQUE NOT NULL,
    description TEXT,
    product_id INTEGER REFERENCES products(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- TRADE POLICY DATA
-- ============================================================================

-- SPS/TBT Notifications
CREATE TABLE policy_notifications (
    id SERIAL PRIMARY KEY,
    notification_id VARCHAR(100) UNIQUE NOT NULL,
    notification_number VARCHAR(100),
    notification_type VARCHAR(10), -- 'SPS' or 'TBT'
    country_id INTEGER REFERENCES countries(id),
    
    -- Content
    title TEXT,
    description TEXT,
    objective TEXT,
    rationale TEXT,
    proposed_measures TEXT,
    
    -- Product Relevance
    relevant_to_koh BOOLEAN DEFAULT false,
    relevant_to_vivaloe BOOLEAN DEFAULT false,
    relevant_to_noyu BOOLEAN DEFAULT false,
    products_covered TEXT[],
    hs_codes TEXT[],
    
    -- Ingredient Restrictions
    affected_ingredients TEXT[],
    banned_ingredients TEXT[],
    restricted_ingredients TEXT[],
    new_requirements TEXT,
    
    -- Dates
    notification_date DATE,
    proposed_adoption_date DATE,
    final_adoption_date DATE,
    comment_deadline DATE,
    
    -- Status
    status VARCHAR(50) DEFAULT 'Active', -- Draft, Active, Final, Withdrawn
    comments_received INTEGER DEFAULT 0,
    
    -- Contact
    enquiry_point TEXT,
    contact_email VARCHAR(255),
    document_links TEXT[],
    
    -- Metadata
    source VARCHAR(100) DEFAULT 'WTO ePing',
    source_url TEXT,
    scraped_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Indexes
    CONSTRAINT check_notification_type CHECK (notification_type IN ('SPS', 'TBT'))
);

-- Tariff Rates
CREATE TABLE tariff_rates (
    id SERIAL PRIMARY KEY,
    tariff_id VARCHAR(100) UNIQUE NOT NULL,
    country_id INTEGER REFERENCES countries(id),
    product_id INTEGER REFERENCES products(id),
    
    -- Product Classification
    hs_code VARCHAR(20),
    hs_code_6digit VARCHAR(6),
    hs_code_8digit VARCHAR(8),
    product_description TEXT,
    
    -- Tariff Details
    mfn_rate DECIMAL(10, 2), -- Most Favored Nation
    preferential_rate DECIMAL(10, 2),
    fta_rate DECIMAL(10, 2), -- Free Trade Agreement
    tariff_type VARCHAR(50),
    unit VARCHAR(50),
    
    -- Additional Duties
    vat_rate DECIMAL(10, 2),
    excise_tax DECIMAL(10, 2),
    other_charges TEXT,
    
    -- Metadata
    source VARCHAR(255), -- USA Trade Online, WITS, WTO
    source_url TEXT,
    effective_date DATE,
    expiry_date DATE,
    scraped_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- COMPANIES (Future Feature)
-- ============================================================================

-- Companies (potential partners, distributors)
CREATE TABLE companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    country_id INTEGER REFERENCES countries(id),
    
    -- Business Details
    industry VARCHAR(255),
    business_type VARCHAR(100), -- Distributor, Wholesaler, Retailer, HORECA
    website VARCHAR(500),
    description TEXT,
    
    -- Contact Information
    email VARCHAR(255),
    phone VARCHAR(50),
    address TEXT,
    city VARCHAR(255),
    
    -- Status
    is_active BOOLEAN DEFAULT true,
    notes TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Company Contacts
CREATE TABLE company_contacts (
    id SERIAL PRIMARY KEY,
    company_id INTEGER REFERENCES companies(id) ON DELETE CASCADE,
    name VARCHAR(255),
    position VARCHAR(255),
    email VARCHAR(255),
    phone VARCHAR(50),
    linkedin VARCHAR(500),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- SYSTEM & AUDIT
-- ============================================================================

-- User Activity Logs
CREATE TABLE activity_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    action VARCHAR(100) NOT NULL, -- login, logout, view_policy, export_data, etc.
    resource VARCHAR(255), -- policies, tariffs, companies
    resource_id INTEGER,
    details JSONB,
    ip_address VARCHAR(50),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Data Sync Logs (Databricks to PostgreSQL)
CREATE TABLE sync_logs (
    id SERIAL PRIMARY KEY,
    sync_type VARCHAR(50) NOT NULL, -- policies, tariffs, full
    status VARCHAR(50) NOT NULL, -- success, failed, partial
    records_synced INTEGER DEFAULT 0,
    records_failed INTEGER DEFAULT 0,
    error_message TEXT,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- System Settings
CREATE TABLE system_settings (
    id SERIAL PRIMARY KEY,
    key VARCHAR(100) UNIQUE NOT NULL,
    value TEXT,
    description TEXT,
    updated_by INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================

-- Users
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role_id ON users(role_id);
CREATE INDEX idx_users_is_active ON users(is_active);

-- Policy Notifications
CREATE INDEX idx_policy_country_id ON policy_notifications(country_id);
CREATE INDEX idx_policy_notification_date ON policy_notifications(notification_date);
CREATE INDEX idx_policy_status ON policy_notifications(status);
CREATE INDEX idx_policy_koh ON policy_notifications(relevant_to_koh) WHERE relevant_to_koh = true;
CREATE INDEX idx_policy_vivaloe ON policy_notifications(relevant_to_vivaloe) WHERE relevant_to_vivaloe = true;
CREATE INDEX idx_policy_noyu ON policy_notifications(relevant_to_noyu) WHERE relevant_to_noyu = true;
CREATE INDEX idx_policy_comment_deadline ON policy_notifications(comment_deadline);

-- Tariff Rates
CREATE INDEX idx_tariff_country_id ON tariff_rates(country_id);
CREATE INDEX idx_tariff_product_id ON tariff_rates(product_id);
CREATE INDEX idx_tariff_hs_code ON tariff_rates(hs_code);
CREATE INDEX idx_tariff_effective_date ON tariff_rates(effective_date);

-- Companies
CREATE INDEX idx_companies_country_id ON companies(country_id);
CREATE INDEX idx_companies_business_type ON companies(business_type);
CREATE INDEX idx_companies_is_active ON companies(is_active);

-- Activity Logs
CREATE INDEX idx_activity_user_id ON activity_logs(user_id);
CREATE INDEX idx_activity_action ON activity_logs(action);
CREATE INDEX idx_activity_created_at ON activity_logs(created_at);

-- ============================================================================
-- TRIGGERS FOR UPDATED_AT
-- ============================================================================

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_countries_updated_at BEFORE UPDATE ON countries
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_products_updated_at BEFORE UPDATE ON products
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_policy_notifications_updated_at BEFORE UPDATE ON policy_notifications
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tariff_rates_updated_at BEFORE UPDATE ON tariff_rates
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_companies_updated_at BEFORE UPDATE ON companies
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- VIEWS FOR COMMON QUERIES
-- ============================================================================

-- View: Policy notifications with country names
CREATE VIEW v_policy_notifications AS
SELECT 
    pn.*,
    c.name as country_name,
    c.code as country_code,
    c.region as country_region
FROM policy_notifications pn
LEFT JOIN countries c ON pn.country_id = c.id;

-- View: Tariff rates with country and product names
CREATE VIEW v_tariff_rates AS
SELECT 
    tr.*,
    c.name as country_name,
    c.code as country_code,
    p.name as product_name,
    p.brand_code
FROM tariff_rates tr
LEFT JOIN countries c ON tr.country_id = c.id
LEFT JOIN products p ON tr.product_id = p.id;

-- View: User activity summary
CREATE VIEW v_user_activity_summary AS
SELECT 
    u.id as user_id,
    u.email,
    u.full_name,
    COUNT(al.id) as total_actions,
    MAX(al.created_at) as last_activity
FROM users u
LEFT JOIN activity_logs al ON u.id = al.user_id
GROUP BY u.id, u.email, u.full_name;

-- ============================================================================
-- COMMENTS
-- ============================================================================

COMMENT ON TABLE users IS 'System users with authentication credentials';
COMMENT ON TABLE user_roles IS 'User roles and permissions';
COMMENT ON TABLE policy_notifications IS 'SPS/TBT notifications from WTO ePing';
COMMENT ON TABLE tariff_rates IS 'Tariff rates by country and product';
COMMENT ON TABLE companies IS 'Potential business partners and distributors';
COMMENT ON TABLE activity_logs IS 'Audit trail of user actions';
COMMENT ON TABLE sync_logs IS 'Data synchronization logs from Databricks';
