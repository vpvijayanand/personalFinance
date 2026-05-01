"""
Alternative migration using Supabase REST API
Since direct PostgreSQL connection is blocked, we'll use the REST API
"""
import os
import json
import requests
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_supabase_client():
    """Get Supabase client configuration"""
    url = os.getenv('SUPABASE_URL')
    service_key = os.getenv('SUPABASE_SERVICE_KEY')
    
    if not url or not service_key:
        raise ValueError("Missing SUPABASE_URL or SUPABASE_SERVICE_KEY in .env file")
    
    return {
        'url': url,
        'headers': {
            'apikey': service_key,
            'Authorization': f'Bearer {service_key}',
            'Content-Type': 'application/json',
            'Prefer': 'return=minimal'
        }
    }

def get_local_database():
    """Connect to local PostgreSQL database"""
    old_db_url = f"postgresql://{os.getenv('OLD_DB_USER', 'postgres')}:{os.getenv('OLD_DB_PASSWORD', 'postgres')}@{os.getenv('OLD_DB_HOST', 'localhost')}:{os.getenv('OLD_DB_PORT', '5432')}/{os.getenv('OLD_DB_NAME', 'financial_db')}"
    engine = create_engine(old_db_url)
    return engine

def export_table_data(engine, table_name):
    """Export data from a local table"""
    print(f"📤 Exporting {table_name}...")
    
    with engine.connect() as conn:
        result = conn.execute(text(f"SELECT * FROM {table_name}"))
        columns = result.keys()
        rows = result.fetchall()
        
        data = []
        for row in rows:
            row_dict = {}
            for i, column in enumerate(columns):
                value = row[i]
                # Convert datetime objects to strings
                if isinstance(value, datetime):
                    row_dict[column] = value.isoformat()
                else:
                    row_dict[column] = value
            data.append(row_dict)
        
        print(f"✅ Exported {len(data)} rows from {table_name}")
        return data

def create_supabase_table_if_needed(supabase_config, table_name):
    """Create table in Supabase if it doesn't exist (via SQL)"""
    # This would require running SQL commands which might not be available via REST
    # We'll assume tables are already created or will be created when we insert data
    pass

def upload_to_supabase(supabase_config, table_name, data):
    """Upload data to Supabase table via REST API"""
    if not data:
        print(f"⚠️  No data to upload for {table_name}")
        return True
    
    print(f"📤 Uploading {len(data)} rows to Supabase {table_name}...")
    
    url = f"{supabase_config['url']}/rest/v1/{table_name}"
    
    try:
        # Upload in batches to avoid timeout
        batch_size = 100
        for i in range(0, len(data), batch_size):
            batch = data[i:i+batch_size]
            
            response = requests.post(
                url,
                headers=supabase_config['headers'],
                json=batch
            )
            
            if response.status_code in [200, 201]:
                print(f"✅ Uploaded batch {i//batch_size + 1}/{(len(data)-1)//batch_size + 1}")
            else:
                print(f"❌ Failed to upload batch: {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
        return True
        
    except Exception as e:
        print(f"❌ Upload failed: {str(e)}")
        return False

def export_local_data_to_files():
    """Export all local data to JSON files as backup"""
    print("💾 Exporting all local data to JSON files...")
    
    engine = get_local_database()
    
    # List of tables to export (in dependency order)
    tables = [
        'users',
        'accounts', 
        'categories',
        'income',
        'expenses',
        'investments',
        'bonds',
        'insurance',
        'liabilities',
        'transfers',
        'recurring_transactions'
    ]
    
    export_data = {}
    
    for table_name in tables:
        try:
            data = export_table_data(engine, table_name)
            export_data[table_name] = data
            
            # Save individual table file
            with open(f'export_{table_name}.json', 'w') as f:
                json.dump(data, f, indent=2, default=str)
                
        except Exception as e:
            print(f"⚠️  Failed to export {table_name}: {str(e)}")
            export_data[table_name] = []
    
    # Save combined file
    with open('full_export.json', 'w') as f:
        json.dump(export_data, f, indent=2, default=str)
    
    print(f"✅ Export complete! Files created:")
    for table in tables:
        print(f"  - export_{table}.json")
    print(f"  - full_export.json")
    
    return export_data

def main():
    print("🚀 Alternative Migration: Local Export")
    print("=" * 50)
    print("Since direct database connection to Supabase is blocked by network restrictions,")
    print("we'll export your local data to files that you can manually import.")
    print()
    
    try:
        # Test local database connection
        print("🔗 Connecting to local database...")
        engine = get_local_database()
        with engine.connect() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM users"))
            user_count = result.fetchone()[0]
            print(f"✅ Local database connected. Found {user_count} users.")
        
        # Export all data to files
        export_data = export_local_data_to_files()
        
        print("\n🎉 Export completed successfully!")
        print("\n📋 Next steps:")
        print("1. The data has been exported to JSON files in your project directory")
        print("2. You can manually review the data before importing")
        print("3. Use the Supabase Dashboard > SQL Editor to run table creation scripts")
        print("4. Import the data using the Supabase Dashboard or API")
        
        print(f"\n📊 Export Summary:")
        total_records = 0
        for table, data in export_data.items():
            count = len(data)
            total_records += count
            print(f"  {table}: {count} records")
        print(f"  Total: {total_records} records")
        
    except Exception as e:
        print(f"❌ Migration failed: {str(e)}")

if __name__ == "__main__":
    main()
