# Babi Trade Policy System - Complete Architecture

## 🏗️ System Overview

Your system needs **TWO separate components**:

1. **Databricks (Backend Data Processing)** - Runs scrapers, stores raw data
2. **External Web Application (Frontend + API)** - User authentication, dashboard, data filtering

### Why Separate?

**Databricks is NOT suitable for:**
- ❌ User authentication and login systems
- ❌ Public-facing web dashboards
- ❌ Real-time user interactions
- ❌ Fine-grained access control

**Databricks IS perfect for:**
- ✅ Running scheduled scraping jobs
- ✅ Processing large datasets
- ✅ Storing data in Delta Lake
- ✅ Data transformation and ETL

## 📊 Complete Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         DATABRICKS                               │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Trade Policy Scraper (Scheduled Jobs)                   │  │
│  │  - WTO ePing                                             │  │
│  │  - USA Trade Online                                      │  │
│  │  - World Bank WITS                                       │  │
│  │  - WTO Tariff Data                                       │  │
│  └────────────────────┬─────────────────────────────────────┘  │
│                       │                                          │
│                       ▼                                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Delta Lake Storage                                       │  │
│  │  - babi_sps_tbt_notifications                            │  │
│  │  - babi_tariff_rates                                     │  │
│  │  - babi_companies (enriched data)                        │  │
│  └────────────────────┬─────────────────────────────────────┘  │
└────────────────────────┼──────────────────────────────────────┘
                         │
                         │ Export via Databricks SQL/API
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    POSTGRESQL DATABASE                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Application Data                                         │  │
│  │  - users (authentication)                                │  │
│  │  - user_roles (privileges)                               │  │
│  │  - companies (from Databricks)                           │  │
│  │  - policies (from Databricks)                            │  │
│  │  - tariffs (from Databricks)                             │  │
│  │  - user_activity_logs                                    │  │
│  └────────────────────┬─────────────────────────────────────┘  │
└────────────────────────┼──────────────────────────────────────┘
                         │
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    BACKEND API (FastAPI)                         │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Authentication                                           │  │
│  │  - JWT token-based auth                                  │  │
│  │  - User login/logout                                     │  │
│  │  - Role-based access control                             │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  API Endpoints                                            │  │
│  │  - GET /api/companies (filterable)                       │  │
│  │  - GET /api/policies (by country, product)               │  │
│  │  - GET /api/tariffs (by country, HS code)                │  │
│  │  - GET /api/dashboard/stats                              │  │
│  │  - POST /api/data/sync (sync from Databricks)            │  │
│  └────────────────────┬─────────────────────────────────────┘  │
└────────────────────────┼──────────────────────────────────────┘
                         │
                         │ REST API (JSON)
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                FRONTEND (React + TypeScript)                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Pages                                                    │  │
│  │  - Login Page (authentication)                           │  │
│  │  - Dashboard (KPIs, company list)                        │  │
│  │  - Company Details (policies, tariffs, contacts)         │  │
│  │  - Policy Alerts (SPS/TBT notifications)                 │  │
│  │  - Tariff Comparison (by country)                        │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Features                                                 │  │
│  │  - User authentication (login/logout)                    │  │
│  │  - Role-based UI (admin vs regular user)                │  │
│  │  - Filtering & search                                    │  │
│  │  - Data visualization (charts, tables)                   │  │
│  │  - Export to CSV/Excel                                   │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## 🔄 Data Flow

### 1. Data Collection (Databricks)
```
Scraper runs weekly
    ↓
Collects policy/tariff data
    ↓
Saves to Delta Lake
    ↓
Triggers data sync job
```

### 2. Data Synchronization
```
Databricks Delta Lake
    ↓
Export to PostgreSQL (via API or direct connection)
    ↓
Backend API reads from PostgreSQL
    ↓
Frontend displays to users
```

### 3. User Interaction
```
User logs in (Frontend)
    ↓
JWT token issued (Backend API)
    ↓
User filters companies/policies (Frontend)
    ↓
API queries PostgreSQL (Backend)
    ↓
Results displayed (Frontend)
```

## 🗄️ Database Schema

### PostgreSQL Tables

#### Users & Authentication
```sql
-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    role VARCHAR(50) DEFAULT 'user', -- 'admin', 'user', 'viewer'
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- User roles and permissions
CREATE TABLE user_roles (
    id SERIAL PRIMARY KEY,
    role_name VARCHAR(50) UNIQUE NOT NULL,
    can_view_policies BOOLEAN DEFAULT true,
    can_view_tariffs BOOLEAN DEFAULT true,
    can_export_data BOOLEAN DEFAULT false,
    can_manage_users BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### Trade Policy Data
```sql
-- Countries
CREATE TABLE countries (
    id SERIAL PRIMARY KEY,
    code VARCHAR(3) UNIQUE NOT NULL, -- ISO 3166-1 alpha-2
    name VARCHAR(255) NOT NULL,
    region VARCHAR(100),
    priority VARCHAR(50) -- 'High', 'Medium', 'Low'
);

-- Products
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL, -- KOH Coconut, VIVALOE, NOYU Teas
    hs_code VARCHAR(20),
    description TEXT,
    keywords TEXT[], -- Array of keywords
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- SPS/TBT Notifications
CREATE TABLE policy_notifications (
    id SERIAL PRIMARY KEY,
    notification_id VARCHAR(100) UNIQUE NOT NULL,
    notification_number VARCHAR(100),
    notification_type VARCHAR(10), -- 'SPS' or 'TBT'
    country_id INTEGER REFERENCES countries(id),
    title TEXT,
    description TEXT,
    relevant_to_koh BOOLEAN DEFAULT false,
    relevant_to_vivaloe BOOLEAN DEFAULT false,
    relevant_to_noyu BOOLEAN DEFAULT false,
    affected_ingredients TEXT[],
    notification_date DATE,
    comment_deadline DATE,
    status VARCHAR(50),
    source_url TEXT,
    scraped_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tariff Rates
CREATE TABLE tariff_rates (
    id SERIAL PRIMARY KEY,
    tariff_id VARCHAR(100) UNIQUE NOT NULL,
    country_id INTEGER REFERENCES countries(id),
    product_id INTEGER REFERENCES products(id),
    hs_code VARCHAR(20),
    mfn_rate DECIMAL(10, 2),
    preferential_rate DECIMAL(10, 2),
    fta_rate DECIMAL(10, 2),
    vat_rate DECIMAL(10, 2),
    source VARCHAR(255),
    effective_date DATE,
    scraped_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Companies (for future partner tracking)
CREATE TABLE companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    country_id INTEGER REFERENCES countries(id),
    industry VARCHAR(255),
    website VARCHAR(500),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User activity logs
CREATE TABLE activity_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    action VARCHAR(100),
    resource VARCHAR(255),
    details JSONB,
    ip_address VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🔐 Authentication Flow

### JWT Token-Based Authentication

```
1. User enters email/password
    ↓
2. Backend validates credentials
    ↓
3. Backend generates JWT token
    ↓
4. Frontend stores token (localStorage/cookie)
    ↓
5. Frontend includes token in all API requests
    ↓
6. Backend validates token on each request
    ↓
7. Backend checks user role/permissions
    ↓
8. Backend returns data based on permissions
```

### User Roles

| Role | View Policies | View Tariffs | Export Data | Manage Users |
|------|--------------|--------------|-------------|--------------|
| **Admin** | ✅ | ✅ | ✅ | ✅ |
| **User** | ✅ | ✅ | ✅ | ❌ |
| **Viewer** | ✅ | ✅ | ❌ | ❌ |

## 🚀 Technology Stack

### Databricks (Data Processing)
- **Language**: Python
- **Framework**: PySpark
- **Storage**: Delta Lake
- **Scheduling**: Databricks Jobs

### Backend API
- **Language**: Python 3.11+
- **Framework**: FastAPI
- **Database**: PostgreSQL 15+
- **ORM**: SQLAlchemy
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt
- **Deployment**: Docker + AWS/Azure/GCP

### Frontend
- **Framework**: React 19 + TypeScript
- **Routing**: React Router v7
- **State Management**: React Context/Zustand
- **UI Components**: TailwindCSS + shadcn/ui
- **Charts**: Recharts
- **HTTP Client**: Axios
- **Build Tool**: Vite
- **Deployment**: Vercel/Netlify/AWS S3

### DevOps
- **Containerization**: Docker
- **CI/CD**: GitHub Actions
- **Monitoring**: Sentry (errors), Grafana (metrics)
- **Logging**: Winston/Pino

## 📁 Project Structure

```
babi-trade-policy-system/
├── databricks/                    # Databricks scraper (existing)
│   ├── trade_policy_schema.py
│   ├── trade_policy_scraper.py
│   └── trade_policy_notebook.py
│
├── backend/                       # FastAPI backend (NEW)
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py               # FastAPI app
│   │   ├── config.py             # Configuration
│   │   ├── database.py           # Database connection
│   │   ├── models/               # SQLAlchemy models
│   │   │   ├── user.py
│   │   │   ├── policy.py
│   │   │   ├── tariff.py
│   │   │   └── company.py
│   │   ├── schemas/              # Pydantic schemas
│   │   │   ├── user.py
│   │   │   ├── policy.py
│   │   │   └── auth.py
│   │   ├── api/                  # API routes
│   │   │   ├── auth.py
│   │   │   ├── policies.py
│   │   │   ├── tariffs.py
│   │   │   └── companies.py
│   │   ├── core/                 # Core functionality
│   │   │   ├── security.py       # JWT, password hashing
│   │   │   └── dependencies.py   # Auth dependencies
│   │   └── services/             # Business logic
│   │       ├── databricks_sync.py
│   │       └── policy_service.py
│   ├── alembic/                  # Database migrations
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── README.md
│
├── frontend/                      # React frontend (adapted from mockup)
│   ├── src/
│   │   ├── components/
│   │   │   ├── Login.tsx         # NEW: Login page
│   │   │   ├── ProtectedRoute.tsx # NEW: Auth guard
│   │   │   ├── Sidebar.tsx
│   │   │   ├── PolicyTable.tsx   # NEW: Policy list
│   │   │   └── TariffTable.tsx   # NEW: Tariff list
│   │   ├── pages/
│   │   │   ├── Login.tsx
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Policies.tsx      # NEW
│   │   │   ├── Tariffs.tsx       # NEW
│   │   │   └── Company.tsx
│   │   ├── services/
│   │   │   ├── api.ts            # Axios instance
│   │   │   ├── auth.ts           # Auth service
│   │   │   └── policy.ts         # Policy API calls
│   │   ├── contexts/
│   │   │   └── AuthContext.tsx   # Auth state management
│   │   ├── types/
│   │   │   ├── auth.ts
│   │   │   ├── policy.ts
│   │   │   └── tariff.ts
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   ├── vite.config.ts
│   └── README.md
│
├── database/                      # Database scripts
│   ├── schema.sql                # Initial schema
│   ├── seed.sql                  # Sample data
│   └── migrations/
│
├── docker-compose.yml            # Local development
├── .env.example
└── README.md
```

## 🔄 Data Sync Strategy

### Option 1: Scheduled Sync (Recommended)
```python
# In backend/app/services/databricks_sync.py

# Run every hour to sync new data from Databricks to PostgreSQL
async def sync_from_databricks():
    # 1. Query Databricks Delta Lake via SQL endpoint
    # 2. Fetch new/updated records
    # 3. Upsert into PostgreSQL
    # 4. Log sync status
```

### Option 2: Event-Driven Sync
```python
# Databricks notebook triggers webhook after scraping
# Backend API receives webhook and syncs data
```

### Option 3: Direct Connection
```python
# Backend connects directly to Databricks SQL Warehouse
# Queries Delta Lake in real-time (may be slower)
```

## 🎯 Implementation Phases

### Phase 1: Database & Backend Setup (Week 1-2)
- ✅ Design PostgreSQL schema
- ✅ Set up FastAPI project structure
- ✅ Implement user authentication (JWT)
- ✅ Create API endpoints for policies/tariffs
- ✅ Implement data sync from Databricks

### Phase 2: Frontend Development (Week 3-4)
- ✅ Adapt existing UI mockup
- ✅ Implement login/logout
- ✅ Create policy/tariff list pages
- ✅ Add filtering and search
- ✅ Integrate with backend API

### Phase 3: Integration & Testing (Week 5)
- ✅ End-to-end testing
- ✅ Performance optimization
- ✅ Security audit
- ✅ User acceptance testing

### Phase 4: Deployment (Week 6)
- ✅ Deploy backend to cloud
- ✅ Deploy frontend to hosting
- ✅ Set up monitoring
- ✅ Documentation

## 🔒 Security Considerations

1. **Authentication**
   - JWT tokens with expiration
   - Refresh token mechanism
   - Password hashing with bcrypt

2. **Authorization**
   - Role-based access control (RBAC)
   - API endpoint protection
   - Data filtering by user role

3. **Data Protection**
   - HTTPS only
   - SQL injection prevention (ORM)
   - XSS protection
   - CORS configuration

4. **Audit Trail**
   - Log all user actions
   - Track data access
   - Monitor suspicious activity

## 📊 Dashboard Features

### For All Users
- View policy notifications (filtered by product)
- View tariff rates (by country)
- Search and filter data
- View company profiles
- Export filtered results to CSV

### For Admin Users
- Manage user accounts
- View activity logs
- Trigger manual data sync
- Configure system settings

## 🚀 Next Steps

1. **Review this architecture** - Confirm it meets your needs
2. **Set up PostgreSQL database** - Create schema
3. **Build FastAPI backend** - Implement authentication and APIs
4. **Adapt React frontend** - Connect to real backend
5. **Deploy and test** - End-to-end testing

---

**Ready to implement?** I'll create the database schema, backend API, and frontend integration in the next steps.
