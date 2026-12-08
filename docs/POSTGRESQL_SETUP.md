# PostgreSQL Installation and Setup Guide for AIShield

**Target System**: Windows 11  
**Required Version**: PostgreSQL 15 or higher  
**Purpose**: Production database for AIShield LLM Security Firewall

---

## Step 1: Download PostgreSQL

1. Visit: https://www.postgresql.org/download/windows/
2. Click **"Download the installer"** (from EnterpriseDB)
3. Download PostgreSQL 16.x for Windows x86-64

**Direct Link**: https://www.enterprisedb.com/downloads/postgres-postgresql-downloads

---

## Step 2: Install PostgreSQL

Run the installer and configure:

### Installation Settings:

| Setting | Value |
|---------|-------|
| **Installation Directory** | `C:\Program Files\PostgreSQL\16` (default) |
| **Data Directory** | `C:\Program Files\PostgreSQL\16\data` (default) |
| **Port** | `5432` (default) |
| **Locale** | `English, United States` (default) |

### ⚠️ IMPORTANT: Set Superuser Password

When prompted for the **postgres superuser password**:

```
Username: postgres
Password: [CHOOSE A STRONG PASSWORD]
```

**⚡ REMEMBER THIS PASSWORD!** You'll need it for database connection.

**Suggestion**: Use a password manager or write it down securely.

### Components to Install:

- ✅ PostgreSQL Server (required)
- ✅ pgAdmin 4 (recommended - GUI tool)
- ✅ Stack Builder (optional)
- ✅ Command Line Tools (required)

---

## Step 3: Verify Installation

### 3.1 Check PostgreSQL Service

Open PowerShell as Administrator:

```powershell
Get-Service -Name postgresql*
```

**Expected output**:
```
Status   Name               DisplayName
------   ----               -----------
Running  postgresql-x64-16  PostgreSQL Database Server 16
```

If not running, start it:
```powershell
Start-Service postgresql-x64-16
```

### 3.2 Test Connection

Open Command Prompt or PowerShell:

```powershell
# Connect to PostgreSQL
psql -U postgres

# You'll be prompted for the password you set during installation
```

**Expected output**:
```
psql (16.x)
Type "help" for help.

postgres=#
```

**Test commands**:
```sql
-- Check version
SELECT version();

-- List databases
\l

-- Quit
\q
```

---

## Step 4: Create AIShield Database

### Option A: Using psql (Command Line)

```powershell
# Connect as postgres user
psql -U postgres

# Create database
CREATE DATABASE aishield;

# Create application user
CREATE USER aishield_user WITH PASSWORD 'your_secure_password_here';

# Grant privileges
GRANT ALL PRIVILEGES ON DATABASE aishield TO aishield_user;

# Connect to the database
\c aishield

# Grant schema privileges (PostgreSQL 15+)
GRANT ALL ON SCHEMA public TO aishield_user;

# Quit
\q
```

### Option B: Using pgAdmin 4 (GUI)

1. Open pgAdmin 4
2. Connect to PostgreSQL (enter postgres password)
3. Right-click **Databases** → **Create** → **Database**
   - **Name**: `aishield`
   - **Owner**: `postgres`
   - Click **Save**

4. Right-click **Login/Group Roles** → **Create** → **Login/Group Role**
   - **General** tab:
     - **Name**: `aishield_user`
   - **Definition** tab:
     - **Password**: `your_secure_password_here`
   - **Privileges** tab:
     - ✅ Can login?
   - Click **Save**

5. Right-click `aishield` database → **Properties** → **Security**
   - Add `aishield_user` with all privileges

---

## Step 5: Configure Environment Variables

### 5.1 Add PostgreSQL to PATH

1. Open **System Properties** → **Environment Variables**
2. Under **System Variables**, find **Path**
3. Click **Edit** → **New**
4. Add: `C:\Program Files\PostgreSQL\16\bin`
5. Click **OK** on all dialogs

### 5.2 Create .env File for AIShield

In your AIShield project folder (`C:\Users\nihar\AI_Shield`):

Create `.env` file with:

```env
# Database Configuration
DATABASE_URL=postgresql://aishield_user:your_secure_password_here@localhost:5432/aishield

# PostgreSQL Connection Details (alternative format)
POSTGRES_USER=aishield_user
POSTGRES_PASSWORD=your_secure_password_here
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=aishield

# Application Settings
SECRET_KEY=your_random_secret_key_here_min_32_chars
ENVIRONMENT=development
```

**⚠️ SECURITY**: 
- Never commit `.env` to Git
- It's already in `.gitignore`
- Share `.env.example` (without real passwords) instead

---

## Step 6: Install Python PostgreSQL Driver

In your AIShield virtual environment:

```powershell
# Activate virtual environment
.venv\Scripts\Activate.ps1

# Install PostgreSQL adapter
pip install psycopg2-binary

# Install SQLAlchemy
pip install sqlalchemy alembic

# Verify installation
python -c "import psycopg2; print('psycopg2 installed successfully')"
```

---

## Step 7: Test Database Connection from Python

Create a test script (`test_db_connection.py`):

```python
import os
from dotenv import load_dotenv
import psycopg2

# Load environment variables
load_dotenv()

try:
    # Connect using DATABASE_URL
    conn = psycopg2.connect(os.getenv('DATABASE_URL'))
    
    # Create cursor
    cur = conn.cursor()
    
    # Test query
    cur.execute('SELECT version();')
    version = cur.fetchone()
    
    print("✅ PostgreSQL connection successful!")
    print(f"Version: {version[0]}")
    
    # Close
    cur.close()
    conn.close()
    
except Exception as e:
    print(f"❌ Connection failed: {e}")
```

Run it:
```powershell
python test_db_connection.py
```

**Expected output**:
```
✅ PostgreSQL connection successful!
Version: PostgreSQL 16.x on x86_64-pc-windows-msvc, compiled by Visual C++ build 1939, 64-bit
```

---

## Step 8: Initialize AIShield Database Schema

Once Python connection works, run:

```powershell
# Initialize database tables
python scripts/init_database.py
```

This will create all required tables:
- users
- conversations
- requests
- audit_logs

---

## Troubleshooting

### Issue 1: "psql is not recognized"

**Solution**: Add PostgreSQL to PATH (see Step 5.1), then restart PowerShell.

### Issue 2: "FATAL: password authentication failed"

**Solution**: Check username and password in `.env` file.

To reset postgres password:
```powershell
# Stop PostgreSQL service
Stop-Service postgresql-x64-16

# Start in single-user mode (requires admin)
# Edit pg_hba.conf to allow trust authentication temporarily
# Then restart and change password
```

### Issue 3: "could not connect to server"

**Solution**: Check if PostgreSQL service is running:
```powershell
Get-Service postgresql-x64-16
Start-Service postgresql-x64-16
```

### Issue 4: Port 5432 already in use

**Solution**: Check if another PostgreSQL instance is running:
```powershell
netstat -ano | findstr :5432
```

Kill the process or change the port in PostgreSQL configuration.

---

## Quick Reference

### Useful PostgreSQL Commands

```powershell
# Start PostgreSQL
Start-Service postgresql-x64-16

# Stop PostgreSQL
Stop-Service postgresql-x64-16

# Restart PostgreSQL
Restart-Service postgresql-x64-16

# Connect to database
psql -U aishield_user -d aishield

# Backup database
pg_dump -U aishield_user aishield > backup.sql

# Restore database
psql -U aishield_user aishield < backup.sql
```

### psql Commands (inside psql)

```sql
\l              -- List databases
\c aishield     -- Connect to aishield database
\dt             -- List tables
\d users        -- Describe users table
\du             -- List users/roles
\q              -- Quit
```

---

## Security Best Practices

1. ✅ Use strong passwords (min 16 characters)
2. ✅ Keep `.env` out of Git
3. ✅ Don't use `postgres` superuser for application
4. ✅ Use `aishield_user` with limited privileges
5. ✅ Enable SSL for production (not required for local dev)
6. ✅ Regular backups
7. ✅ Update PostgreSQL regularly

---

## Next Steps

After PostgreSQL is installed and tested:

1. ✅ Verify connection with test script
2. ✅ Run database initialization script
3. ✅ Continue with Phase 4 (User Authentication)

---

## Estimated Time

- **Download**: 5-10 minutes
- **Installation**: 5-10 minutes
- **Configuration**: 5-10 minutes
- **Testing**: 5 minutes

**Total**: ~30 minutes

---

**Status**: Ready for PostgreSQL installation

**Next**: Install PostgreSQL, then notify me to continue with Phase 2 (Model Experiments) while database is being set up! 🚀
