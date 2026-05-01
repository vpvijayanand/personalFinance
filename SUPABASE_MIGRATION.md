# 🚀 Supabase Migration Guide

Follow these steps to migrate your Personal Finance Manager from local PostgreSQL to Supabase.

## Prerequisites

1. **Create a Supabase account** at https://supabase.com
2. **Create a new project** in Supabase dashboard

## Step 1: Get Supabase Credentials

1. Go to your Supabase project dashboard
2. Navigate to **Settings** > **Database**
3. Copy the connection details:
   - Host (e.g., `db.xxxxxxxxxxxxx.supabase.co`)
   - Database name (usually `postgres`)
   - Port (usually `5432`)
   - User (usually `postgres`)
   - Password (you set this during project creation)

4. Navigate to **Settings** > **API**
5. Copy these keys:
   - Project URL
   - `anon` key (for public access)
   - `service_role` key (for admin operations)

## Step 2: Configure Environment

1. **Copy the example environment file:**
   ```powershell
   Copy-Item .env.example .env
   ```

2. **Edit `.env` file** with your Supabase details:
   ```
   # Supabase Configuration
   SUPABASE_URL=https://your-project-ref.supabase.co
   SUPABASE_KEY=your-anon-key
   SUPABASE_SERVICE_KEY=your-service-role-key

   # Database Connection
   DB_HOST=db.your-project-ref.supabase.co
   DB_PORT=5432
   DB_NAME=postgres
   DB_USER=postgres
   DB_PASSWORD=your-supabase-password

   # Keep old database details for migration
   OLD_DB_HOST=localhost
   OLD_DB_PORT=5432
   OLD_DB_NAME=financial_db
   OLD_DB_USER=postgres
   OLD_DB_PASSWORD=postgres
   ```

## Step 3: Run Migration

1. **Make sure your local PostgreSQL is running** (for data export)

2. **Run the migration script:**
   ```powershell
   cd "c:\apps\financial management"
   .\.venv\Scripts\python.exe migrate_to_supabase.py
   ```

3. **The script will:**
   - Connect to both databases
   - Create all tables in Supabase
   - Migrate all your data
   - Show progress and final statistics

## Step 4: Verify Migration

1. **Check Supabase Dashboard:**
   - Go to **Table Editor**
   - Verify all tables exist with data

2. **Test the Application:**
   ```powershell
   .\.venv\Scripts\python.exe app.py
   ```

3. **Login and verify:**
   - All your accounts, investments, expenses are present
   - Dashboard shows correct data

## Step 5: Security (Important!)

1. **Enable Row Level Security (RLS)** in Supabase:
   - Go to **Authentication** > **Policies**
   - Enable RLS for sensitive tables

2. **Update your SECRET_KEY** in `.env`

3. **Consider using environment-specific configs** for production

## Troubleshooting

### Connection Issues
- Verify your Supabase password is correct
- Check if your IP is allowlisted (Supabase > Settings > Database > Network)

### Migration Errors
- Ensure local PostgreSQL is running
- Check if all tables exist in the source database
- Review error messages for specific issues

### Data Verification
- Compare row counts between old and new databases
- Test critical functions like adding expenses, viewing reports

## Benefits of Supabase

✅ **Cloud-hosted** - No local database management  
✅ **Automatic backups** - Data is safe  
✅ **Scalability** - Grows with your data  
✅ **Real-time features** - Potential for live updates  
✅ **Authentication** - Built-in auth features  
✅ **Dashboard** - Web interface to view/edit data  

## Rollback Plan

If you need to go back to local PostgreSQL:
1. Change `.env` to use `OLD_DB_*` values
2. Restart the application
3. Your local data remains unchanged during migration

---

🎉 **You're all set!** Your Personal Finance Manager now runs on Supabase cloud database.
