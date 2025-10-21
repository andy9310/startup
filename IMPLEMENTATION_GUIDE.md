# Babi Trade Policy System - Complete Implementation Guide

## 📋 Overview

This guide will help you implement the complete system with:
1. **Databricks** - Background scraping and data processing
2. **PostgreSQL** - Application database
3. **FastAPI Backend** - REST API with authentication
4. **React Frontend** - User dashboard

## 🎯 Architecture Summary

```
Databricks (Scraper) → PostgreSQL (Database) → FastAPI (Backend API) → React (Frontend)
```

- **Databricks**: Runs weekly, scrapes policy/tariff data, stores in Delta Lake
- **PostgreSQL**: Stores user accounts, synced policy/tariff data
- **FastAPI**: Provides REST API with JWT authentication
- **React**: User-facing dashboard with login, filtering, export

## 📦 Prerequisites

### Required Software
- **Python 3.11+**
- **Node.js 18+** and npm
- **PostgreSQL 15+**
- **Docker** (optional, for containerization)
- **Databricks Account** (for scraper)

### Required Accounts
- Databricks workspace
- Cloud hosting (AWS/Azure/GCP) or local development

## 🚀 Step-by-Step Implementation

### Phase 1: Database Setup (30 minutes)

#### 1.1 Install PostgreSQL

**Windows:**
```powershell
# Download from https://www.postgresql.org/download/windows/
# Or use chocolatey
choco install postgresql
```

**Mac:**
```bash
brew install postgresql@15
brew services start postgresql@15
```

**Linux:**
```bash
sudo apt-get update
sudo apt-get install postgresql-15
```

#### 1.2 Create Database

```bash
# Connect to PostgreSQL
psql -U postgres

# In psql prompt:
CREATE DATABASE babi_trade_policy;
CREATE USER babi_admin WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE babi_trade_policy TO babi_admin;
\q
```

#### 1.3 Run Schema and Seed Scripts

```bash
# Navigate to database folder
cd c:\Users\user\Desktop\startup\startup\database

# Run schema
psql -U babi_admin -d babi_trade_policy -f schema.sql

# Run seed data
psql -U babi_admin -d babi_trade_policy -f seed.sql
```

#### 1.4 Verify Database

```bash
psql -U babi_admin -d babi_trade_policy

# Check tables
\dt

# Check sample data
SELECT * FROM users;
SELECT * FROM products;
SELECT * FROM countries;
```

**Expected Output:**
- 3 user roles (admin, user, viewer)
- 1 admin user (admin@babi.com)
- 21 countries
- 3 products (KOH, VIVALOE, NOYU)
- Sample policy notifications and tariffs

---

### Phase 2: Backend API Setup (1-2 hours)

#### 2.1 Create Backend Project Structure

```bash
cd c:\Users\user\Desktop\startup\startup
mkdir backend
cd backend
```

#### 2.2 Create Virtual Environment

```bash
# Create venv
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate
```

#### 2.3 Install Dependencies

Create `requirements.txt`:
```txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
sqlalchemy==2.0.25
psycopg2-binary==2.9.9
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
pydantic==2.5.3
pydantic-settings==2.1.0
python-dotenv==1.0.0
alembic==1.13.1
```

```bash
pip install -r requirements.txt
```

#### 2.4 Create Project Structure

```bash
mkdir -p app/api app/core app/models app/schemas app/services
touch app/__init__.py
touch app/main.py
touch app/config.py
touch app/database.py
```

#### 2.5 Create `.env` File

```bash
# Create .env in backend folder
cat > .env << EOL
# Database
DATABASE_URL=postgresql://babi_admin:your_secure_password@localhost:5432/babi_trade_policy

# Security
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# CORS
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000

# Environment
ENVIRONMENT=development
EOL
```

#### 2.6 Implement Core Files

I'll create the essential backend files in the next step. The backend will include:
- **Authentication** (JWT tokens, password hashing)
- **User Management** (login, logout, user CRUD)
- **Policy API** (list, filter, search policies)
- **Tariff API** (list, filter tariffs by country/product)
- **Dashboard API** (statistics, KPIs)

---

### Phase 3: Frontend Setup (1-2 hours)

#### 3.1 Navigate to Frontend

```bash
cd c:\Users\user\Desktop\startup\startup\UI-mockup\trado\TRADO_CODE
```

#### 3.2 Install Dependencies

```bash
npm install
```

#### 3.3 Install Additional Packages

```bash
# For API calls and authentication
npm install axios
npm install jwt-decode
npm install @tanstack/react-query
```

#### 3.4 Create Environment File

```bash
# Create .env in TRADO_CODE folder
cat > .env << EOL
VITE_API_URL=http://localhost:8000/api
VITE_APP_NAME=Babi Trade Policy System
EOL
```

#### 3.5 Adapt Frontend for Real Data

The existing mockup needs modifications:
1. **Add Login Page** - User authentication
2. **Add Auth Context** - Manage authentication state
3. **Replace Mock Data** - Connect to backend API
4. **Add Policy/Tariff Pages** - Display real data
5. **Add Filtering** - Filter by country, product, date

---

### Phase 4: Databricks Integration (30 minutes)

#### 4.1 Upload Scraper to Databricks

Follow the previous guide to upload:
- `trade_policy_schema.py`
- `trade_policy_scraper.py`
- `trade_policy_notebook.py`

#### 4.2 Schedule Scraping Job

1. Create Databricks job
2. Schedule: Weekly on Monday, 9:00 AM
3. Configure to export data to PostgreSQL

#### 4.3 Create Data Sync Script

The backend will include a sync service that:
1. Connects to Databricks SQL Warehouse
2. Queries Delta Lake tables
3. Syncs new/updated records to PostgreSQL
4. Logs sync status

---

## 🔐 Authentication Flow

### User Login Process

```
1. User enters email/password on frontend
   ↓
2. Frontend sends POST /api/auth/login
   ↓
3. Backend validates credentials
   ↓
4. Backend generates JWT token
   ↓
5. Frontend stores token in localStorage
   ↓
6. Frontend includes token in all API requests (Authorization: Bearer <token>)
   ↓
7. Backend validates token on each request
   ↓
8. Backend checks user role/permissions
   ↓
9. Backend returns data based on permissions
```

### Default Credentials

**Email:** `admin@babi.com`  
**Password:** `Admin123!`

⚠️ **IMPORTANT:** Change this password immediately after first login!

---

## 📊 API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout
- `POST /api/auth/refresh` - Refresh token
- `GET /api/auth/me` - Get current user

### Policies
- `GET /api/policies` - List all policies (with filters)
- `GET /api/policies/{id}` - Get policy details
- `GET /api/policies/stats` - Policy statistics

### Tariffs
- `GET /api/tariffs` - List all tariffs (with filters)
- `GET /api/tariffs/{id}` - Get tariff details
- `GET /api/tariffs/compare` - Compare tariffs across countries

### Dashboard
- `GET /api/dashboard/stats` - Dashboard KPIs
- `GET /api/dashboard/recent-policies` - Recent policy updates
- `GET /api/dashboard/high-tariffs` - Countries with highest tariffs

### Admin
- `GET /api/admin/users` - List users (admin only)
- `POST /api/admin/users` - Create user (admin only)
- `PUT /api/admin/users/{id}` - Update user (admin only)
- `DELETE /api/admin/users/{id}` - Delete user (admin only)

### Data Sync
- `POST /api/sync/databricks` - Trigger manual sync (admin only)
- `GET /api/sync/logs` - View sync logs

---

## 🧪 Testing

### Test Database Connection

```bash
cd backend
python -c "from app.database import engine; print('Database connected!' if engine else 'Failed')"
```

### Test Backend API

```bash
# Start backend
cd backend
uvicorn app.main:app --reload

# In another terminal, test endpoints
curl http://localhost:8000/api/health
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@babi.com","password":"Admin123!"}'
```

### Test Frontend

```bash
cd UI-mockup/trado/TRADO_CODE
npm run dev

# Open browser to http://localhost:5173
```

---

## 🚀 Deployment

### Backend Deployment (Docker)

```dockerfile
# Dockerfile for backend
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
# Build and run
docker build -t babi-backend .
docker run -p 8000:8000 --env-file .env babi-backend
```

### Frontend Deployment

```bash
# Build for production
npm run build

# Deploy to Vercel/Netlify or serve with nginx
```

### Database Deployment

- Use managed PostgreSQL (AWS RDS, Azure Database, Google Cloud SQL)
- Or deploy with Docker

---

## 📈 Monitoring & Maintenance

### Database Backups

```bash
# Backup database
pg_dump -U babi_admin babi_trade_policy > backup_$(date +%Y%m%d).sql

# Restore database
psql -U babi_admin babi_trade_policy < backup_20250101.sql
```

### Log Monitoring

- Backend logs: Check FastAPI logs
- Frontend logs: Browser console
- Database logs: PostgreSQL logs
- Databricks logs: Job run history

### Regular Tasks

- **Daily**: Monitor sync logs
- **Weekly**: Review policy notifications
- **Monthly**: Database backup, user activity review
- **Quarterly**: Security audit, performance optimization

---

## 🔧 Troubleshooting

### Database Connection Issues

```bash
# Check PostgreSQL is running
pg_isready -h localhost -p 5432

# Check database exists
psql -U postgres -l | grep babi_trade_policy

# Test connection
psql -U babi_admin -d babi_trade_policy -c "SELECT 1;"
```

### Backend Issues

```bash
# Check Python version
python --version  # Should be 3.11+

# Check dependencies
pip list | grep fastapi

# Run with debug
uvicorn app.main:app --reload --log-level debug
```

### Frontend Issues

```bash
# Check Node version
node --version  # Should be 18+

# Clear cache
rm -rf node_modules package-lock.json
npm install

# Check environment variables
cat .env
```

---

## 📚 Next Steps

1. **Review Architecture** - Understand the system design
2. **Set Up Database** - Create PostgreSQL database
3. **Implement Backend** - I'll create the FastAPI code
4. **Adapt Frontend** - Modify React app for real data
5. **Test Integration** - End-to-end testing
6. **Deploy** - Production deployment

---

## 🤝 Need Help?

Refer to:
- `SYSTEM_ARCHITECTURE.md` - Complete architecture overview
- `TRADE_POLICY_README.md` - Databricks scraper documentation
- `database/schema.sql` - Database structure
- Backend API documentation (auto-generated at `/docs`)

---

**Ready to implement?** Let me know which phase you'd like to start with, and I'll create the detailed code files!
