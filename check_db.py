import psycopg2

try:
    conn = psycopg2.connect(host='localhost', port=5432, user='postgres', password='postgres', dbname='postgres')
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM pg_database WHERE datname='financial_db'")
    exists = cur.fetchone()
    if exists:
        print("DB 'financial_db' already exists.")
    else:
        cur.execute("CREATE DATABASE financial_db")
        print("DB 'financial_db' created successfully.")
    cur.close()
    conn.close()
except Exception as e:
    print(f"Error: {e}")
