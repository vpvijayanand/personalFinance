"""Test Supabase database connection"""
import os
from urllib.parse import quote_plus
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

def test_connection():
    """Test connection to Supabase database"""
    
    # Database connection details
    user = os.getenv('DB_USER', 'postgres')
    password = quote_plus(os.getenv('DB_PASSWORD'))
    host = os.getenv('DB_HOST')
    port = os.getenv('DB_PORT', '5432')
    db_name = os.getenv('DB_NAME', 'postgres')
    
    # Try different connection approaches
    connection_urls = [
        # Standard connection
        f"postgresql://{user}:{password}@{host}:{port}/{db_name}",
        # With SSL mode
        f"postgresql://{user}:{password}@{host}:{port}/{db_name}?sslmode=require",
        # With additional SSL parameters
        f"postgresql://{user}:{password}@{host}:{port}/{db_name}?sslmode=require&sslcert=&sslkey=&sslrootcert="
    ]
    
    for i, url in enumerate(connection_urls, 1):
        print(f"\n🔗 Testing connection method {i}...")
        print(f"Host: {host}:{port}")
        print(f"Database: {db_name}")
        print(f"User: {user}")
        
        try:
            engine = create_engine(url, connect_args={"connect_timeout": 10})
            with engine.connect() as conn:
                result = conn.execute(text("SELECT version()"))
                version = result.fetchone()[0]
                print(f"✅ Connection successful!")
                print(f"PostgreSQL version: {version}")
                return True
                
        except Exception as e:
            print(f"❌ Connection failed: {str(e)}")
            
    return False

if __name__ == "__main__":
    print("🚀 Testing Supabase Database Connection...")
    print("=" * 50)
    
    if test_connection():
        print("\n🎉 Connection test successful! Ready to proceed with migration.")
    else:
        print("\n💡 Connection test failed. Please check your Supabase settings.")
        print("\nTroubleshooting steps:")
        print("1. Verify database password in Supabase Dashboard > Settings > Database")
        print("2. Check if your IP is whitelisted in Supabase Dashboard > Settings > Database > Network Restrictions")
        print("3. Ensure you're using the correct project reference URL")
