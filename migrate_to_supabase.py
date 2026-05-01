"""
Migration script to transfer data from local PostgreSQL to Supabase
Run this script after setting up your Supabase database
"""
import os
import sys
from datetime import datetime
from urllib.parse import quote_plus
from sqlalchemy import create_engine, MetaData, Table
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_database_engines():
    """Create database engines for old and new databases"""
    
    # Old database (local PostgreSQL)
    old_user = os.getenv('OLD_DB_USER', 'postgres')
    old_password = quote_plus(os.getenv('OLD_DB_PASSWORD', 'postgres'))
    old_host = os.getenv('OLD_DB_HOST', 'localhost')
    old_port = os.getenv('OLD_DB_PORT', '5432')
    old_db = os.getenv('OLD_DB_NAME', 'financial_db')
    old_db_url = f"postgresql://{old_user}:{old_password}@{old_host}:{old_port}/{old_db}"
    
    # New database (Supabase)
    new_user = os.getenv('DB_USER', 'postgres')
    new_password = quote_plus(os.getenv('DB_PASSWORD'))
    new_host = os.getenv('DB_HOST')
    new_port = os.getenv('DB_PORT', '5432')
    new_db = os.getenv('DB_NAME', 'postgres')
    new_db_url = f"postgresql://{new_user}:{new_password}@{new_host}:{new_port}/{new_db}"
    
    print(f"🔗 Connecting to old database: {old_host}:{old_port}/{old_db}")
    print(f"🔗 Connecting to new database: {new_host}:{new_port}/{new_db}")
    
    old_engine = create_engine(old_db_url)
    new_engine = create_engine(new_db_url)
    
    return old_engine, new_engine

def create_tables_in_supabase():
    """Create all tables in Supabase using our models"""
    print("\n📋 Creating tables in Supabase...")
    
    # Import our app and models
    sys.path.append(os.path.dirname(__file__))
    from app import create_app
    from models import db
    
    # Create app with Supabase config
    app = create_app()
    
    with app.app_context():
        # Drop all tables and recreate (fresh start)
        db.drop_all()
        db.create_all()
        print("✅ All tables created in Supabase")

def migrate_table_data(old_engine, new_engine, table_name, batch_size=1000):
    """Migrate data from old table to new table"""
    print(f"\n📦 Migrating {table_name}...")
    
    # Create sessions
    OldSession = sessionmaker(bind=old_engine)
    NewSession = sessionmaker(bind=new_engine)
    
    old_session = OldSession()
    new_session = NewSession()
    
    try:
        # Get table metadata
        old_metadata = MetaData()
        old_metadata.reflect(bind=old_engine)
        new_metadata = MetaData()
        new_metadata.reflect(bind=new_engine)
        
        if table_name not in old_metadata.tables:
            print(f"  ⚠️ Table {table_name} not found in old database")
            return 0
            
        if table_name not in new_metadata.tables:
            print(f"  ⚠️ Table {table_name} not found in new database")
            return 0
        
        old_table = old_metadata.tables[table_name]
        new_table = new_metadata.tables[table_name]
        
        # Get all data from old table
        result = old_session.execute(old_table.select())
        rows = result.fetchall()
        
        if not rows:
            print(f"  📭 No data in {table_name}")
            return 0
        
        # Insert data in batches
        rows_migrated = 0
        for i in range(0, len(rows), batch_size):
            batch = rows[i:i + batch_size]
            
            # Convert rows to dictionaries
            batch_data = []
            for row in batch:
                row_dict = {}
                for column in old_table.columns:
                    value = getattr(row, column.name)
                    # Handle datetime objects
                    if isinstance(value, datetime):
                        row_dict[column.name] = value
                    else:
                        row_dict[column.name] = value
                batch_data.append(row_dict)
            
            # Insert batch
            new_session.execute(new_table.insert(), batch_data)
            new_session.commit()
            rows_migrated += len(batch)
            print(f"  ✅ Migrated {rows_migrated}/{len(rows)} rows")
        
        print(f"  ✅ {table_name}: {rows_migrated} rows migrated")
        return rows_migrated
        
    except Exception as e:
        print(f"  ❌ Error migrating {table_name}: {e}")
        new_session.rollback()
        return 0
    finally:
        old_session.close()
        new_session.close()

def main():
    """Main migration process"""
    print("🚀 Starting migration to Supabase...")
    print("=" * 50)
    
    if not os.getenv('DB_PASSWORD'):
        print("❌ Please set up your .env file with Supabase credentials first!")
        print("   Copy .env.example to .env and fill in your Supabase details")
        return
    
    try:
        # Get database connections
        old_engine, new_engine = get_database_engines()
        
        # Test connections
        print("\n🔍 Testing connections...")
        with old_engine.connect() as conn:
            print("✅ Old database connection successful")
        with new_engine.connect() as conn:
            print("✅ New database connection successful")
        
        # Create tables in Supabase
        create_tables_in_supabase()
        
        # Tables to migrate (in dependency order)
        tables_to_migrate = [
            'users',
            'expense_categories',
            'expense_subcategories', 
            'income_categories',
            'accounts',
            'income',
            'expenses',
            'investments',
            'insurance',
            'liabilities',
            'transfers',
            'recurring_transactions',
            'notifications',
            'budgets'
        ]
        
        total_migrated = 0
        print(f"\n📋 Migrating {len(tables_to_migrate)} tables...")
        
        for table_name in tables_to_migrate:
            migrated = migrate_table_data(old_engine, new_engine, table_name)
            total_migrated += migrated
        
        print("\n" + "=" * 50)
        print(f"🎉 Migration completed!")
        print(f"📊 Total records migrated: {total_migrated}")
        print(f"🔧 Update your .env file to point to Supabase")
        print(f"🚀 Restart your app to use the new database")
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
