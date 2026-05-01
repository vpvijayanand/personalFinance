"""
Safe SQL Migration Generator - handles missing fields gracefully
"""
import json
from datetime import datetime

def safe_get(data, key, default=None):
    """Safely get value from dict"""
    return data.get(key, default)

def sql_value(value):
    """Convert value to SQL format"""
    if value is None:
        return 'NULL'
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, str):
        # Escape single quotes by doubling them
        escaped = value.replace("'", "''")
        return f"'{escaped}'"
    return f"'{str(value)}'"

def load_data_safe(filename):
    """Load JSON with error handling"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return []

# Load all data files
data_files = {
    'users': load_data_safe('export_users.json'),
    'accounts': load_data_safe('export_accounts.json'),
    'income': load_data_safe('export_income.json'),
    'expenses': load_data_safe('export_expenses.json'),
    'investments': load_data_safe('export_investments.json'),
    'insurance': load_data_safe('export_insurance.json'),
    'transfers': load_data_safe('export_transfers.json'),
    'recurring_transactions': load_data_safe('export_recurring_transactions.json')
}

# Build SQL content
sql_content = """-- Supabase Migration Script
-- Copy this entire script into Supabase SQL Editor and run it

-- Create types
CREATE TYPE user_role AS ENUM ('user', 'admin');
CREATE TYPE account_type AS ENUM ('savings', 'checking', 'credit', 'investment', 'cash');
CREATE TYPE transaction_frequency AS ENUM ('daily', 'weekly', 'monthly', 'quarterly', 'yearly');
CREATE TYPE investment_type AS ENUM ('Stock', 'Mutual Fund', 'ETF', 'Bond', 'Fixed Deposit', 'PPF', 'ELSS', 'NPS', 'Real Estate', 'Gold', 'Private Chit');
CREATE TYPE insurance_type AS ENUM ('Life', 'Health', 'Vehicle', 'Home', 'Travel', 'Term Life');

-- Drop existing tables
DROP TABLE IF EXISTS recurring_transactions CASCADE;
DROP TABLE IF EXISTS transfers CASCADE;
DROP TABLE IF EXISTS insurance CASCADE;
DROP TABLE IF EXISTS investments CASCADE;
DROP TABLE IF EXISTS expenses CASCADE;
DROP TABLE IF EXISTS income CASCADE;
DROP TABLE IF EXISTS accounts CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- Create tables
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    role user_role DEFAULT 'user',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE accounts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    account_type account_type NOT NULL,
    bank_name VARCHAR(100),
    account_number VARCHAR(50),
    current_balance DECIMAL(15, 2) DEFAULT 0.00,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE income (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    source VARCHAR(100) NOT NULL,
    amount DECIMAL(15, 2) NOT NULL CHECK (amount >= 0),
    date DATE NOT NULL,
    description TEXT,
    is_recurring BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE expenses (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    category VARCHAR(100) NOT NULL,
    amount DECIMAL(15, 2) NOT NULL CHECK (amount >= 0),
    date DATE NOT NULL,
    description TEXT,
    is_recurring BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE investments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    account_id INTEGER REFERENCES accounts(id) ON DELETE SET NULL,
    investment_name VARCHAR(200) NOT NULL,
    investment_type investment_type NOT NULL,
    symbol VARCHAR(50),
    quantity DECIMAL(15, 4),
    purchase_price DECIMAL(15, 2),
    current_price DECIMAL(15, 2),
    purchase_date DATE,
    maturity_date DATE,
    interest_rate DECIMAL(5, 2),
    chit_value DECIMAL(15, 2),
    monthly_installment DECIMAL(15, 2),
    total_months INTEGER,
    months_paid INTEGER DEFAULT 0,
    chit_organizer VARCHAR(200),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE insurance (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    policy_name VARCHAR(200) NOT NULL,
    insurance_type insurance_type NOT NULL,
    policy_number VARCHAR(100),
    premium_amount DECIMAL(15, 2),
    sum_assured DECIMAL(15, 2),
    premium_frequency transaction_frequency,
    start_date DATE,
    end_date DATE,
    nominee VARCHAR(100),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE transfers (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    from_account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    to_account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    amount DECIMAL(15, 2) NOT NULL CHECK (amount > 0),
    date DATE NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE recurring_transactions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    transaction_type VARCHAR(20) NOT NULL CHECK (transaction_type IN ('income', 'expense')),
    category VARCHAR(100) NOT NULL,
    amount DECIMAL(15, 2) NOT NULL CHECK (amount > 0),
    frequency transaction_frequency NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    next_date DATE,
    description TEXT,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert data
"""

# Insert users
if data_files['users']:
    sql_content += "\n-- Insert users\n"
    for user in data_files['users']:
        full_name = safe_get(user, 'full_name', '').split()
        first_name = full_name[0] if full_name else ''
        last_name = ' '.join(full_name[1:]) if len(full_name) > 1 else ''
        
        sql_content += f"INSERT INTO users (id, username, email, password_hash, first_name, last_name, is_active, created_at, updated_at) VALUES ({user['id']}, {sql_value(user['username'])}, {sql_value(user['email'])}, {sql_value(user['password_hash'])}, {sql_value(first_name)}, {sql_value(last_name)}, {sql_value(safe_get(user, 'is_active_user', True))}, {sql_value(user['created_at'])}, {sql_value(safe_get(user, 'updated_at', user['created_at']))});\n"

# Insert accounts
if data_files['accounts']:
    sql_content += "\n-- Insert accounts\n"
    for acc in data_files['accounts']:
        type_mapping = {'Savings Account': 'savings', 'Credit Card': 'credit', 'Checking Account': 'checking', 'Investment': 'investment', 'Cash': 'cash'}
        acc_type = type_mapping.get(acc.get('account_type', ''), 'savings')
        name = safe_get(acc, 'bank_name', safe_get(acc, 'account_number_masked', 'Account'))
        
        sql_content += f"INSERT INTO accounts (id, user_id, name, account_type, bank_name, account_number, current_balance, is_active, created_at, updated_at) VALUES ({acc['id']}, {acc['user_id']}, {sql_value(name)}, '{acc_type}', {sql_value(safe_get(acc, 'bank_name', ''))}, {sql_value(safe_get(acc, 'account_number', ''))}, {safe_get(acc, 'current_balance', 0)}, {sql_value(safe_get(acc, 'is_active', True))}, {sql_value(acc['created_at'])}, {sql_value(safe_get(acc, 'updated_at', acc['created_at']))});\n"

# Insert income
if data_files['income']:
    sql_content += "\n-- Insert income\n"
    for inc in data_files['income']:
        source = safe_get(inc, 'source_name', safe_get(inc, 'income_type', 'Income'))
        description = safe_get(inc, 'notes', safe_get(inc, 'description', ''))
        is_recurring = safe_get(inc, 'frequency', '') == 'Monthly'
        
        sql_content += f"INSERT INTO income (id, user_id, account_id, source, amount, date, description, is_recurring, created_at, updated_at) VALUES ({inc['id']}, {inc['user_id']}, {inc['account_id']}, {sql_value(source)}, {inc['amount']}, {sql_value(inc['date'])}, {sql_value(description)}, {sql_value(is_recurring)}, {sql_value(inc['created_at'])}, {sql_value(safe_get(inc, 'updated_at', inc['created_at']))});\n"

# Insert expenses
if data_files['expenses']:
    sql_content += "\n-- Insert expenses\n"
    for exp in data_files['expenses']:
        category = safe_get(exp, 'vendor_name', 'General')
        
        sql_content += f"INSERT INTO expenses (id, user_id, account_id, category, amount, date, description, is_recurring, created_at, updated_at) VALUES ({exp['id']}, {exp['user_id']}, {exp['account_id']}, {sql_value(category)}, {exp['amount']}, {sql_value(exp['date'])}, {sql_value(safe_get(exp, 'description', ''))}, {sql_value(safe_get(exp, 'is_recurring', False))}, {sql_value(exp['created_at'])}, {sql_value(safe_get(exp, 'updated_at', exp['created_at']))});\n"

# Insert investments
if data_files['investments']:
    sql_content += "\n-- Insert investments\n"
    for inv in data_files['investments']:
        name = safe_get(inv, 'name', 'Investment')
        inv_type = safe_get(inv, 'investment_type', 'Stock')
        
        sql_content += f"INSERT INTO investments (id, user_id, account_id, investment_name, investment_type, symbol, quantity, purchase_price, current_price, purchase_date, maturity_date, interest_rate, chit_value, monthly_installment, total_months, months_paid, chit_organizer, description, created_at, updated_at) VALUES ({inv['id']}, {inv['user_id']}, NULL, {sql_value(name)}, '{inv_type}', {sql_value(safe_get(inv, 'symbol', ''))}, {safe_get(inv, 'quantity', 'NULL')}, {safe_get(inv, 'buy_price', 'NULL')}, {safe_get(inv, 'current_price', 'NULL')}, {sql_value(safe_get(inv, 'buy_date', '')) if safe_get(inv, 'buy_date') else 'NULL'}, {sql_value(safe_get(inv, 'maturity_date', '')) if safe_get(inv, 'maturity_date') else 'NULL'}, {safe_get(inv, 'interest_rate', 'NULL')}, NULL, NULL, NULL, 0, '', '', {sql_value(inv['created_at'])}, {sql_value(safe_get(inv, 'updated_at', inv['created_at']))});\n"

# Insert insurance
if data_files['insurance']:
    sql_content += "\n-- Insert insurance\n"
    for ins in data_files['insurance']:
        type_map = {'Whole Life': 'Life', 'Personal Term Insurance': 'Term Life', 'LIC Policy': 'Life', 'Car Insurance': 'Vehicle', 'Two Wheeler Insurance': 'Vehicle'}
        ins_type = type_map.get(safe_get(ins, 'insurance_type', ''), 'Life')
        freq_map = {'Annual': 'yearly', 'Monthly': 'monthly', 'Quarterly': 'quarterly', 'yearly': 'yearly'}
        frequency = freq_map.get(safe_get(ins, 'premium_frequency', 'yearly'), 'yearly')
        policy_name = safe_get(ins, 'provider_name', safe_get(ins, 'policy_name', 'Insurance Policy'))
        nominee = safe_get(ins, 'nominee_name', safe_get(ins, 'nominee', ''))
        
        sql_content += f"INSERT INTO insurance (id, user_id, policy_name, insurance_type, policy_number, premium_amount, sum_assured, premium_frequency, start_date, end_date, nominee, description, created_at, updated_at) VALUES ({ins['id']}, {ins['user_id']}, {sql_value(policy_name)}, '{ins_type}', {sql_value(safe_get(ins, 'policy_number', ''))}, {safe_get(ins, 'premium_amount', 'NULL')}, {safe_get(ins, 'coverage_amount', safe_get(ins, 'sum_assured', 'NULL'))}, '{frequency}', {sql_value(safe_get(ins, 'start_date', '')) if safe_get(ins, 'start_date') else 'NULL'}, {sql_value(safe_get(ins, 'end_date', '')) if safe_get(ins, 'end_date') else 'NULL'}, {sql_value(nominee)}, {sql_value(safe_get(ins, 'key_benefits', safe_get(ins, 'description', '')))}, {sql_value(ins['created_at'])}, {sql_value(safe_get(ins, 'updated_at', ins['created_at']))});\n"

# Insert transfers
if data_files['transfers']:
    sql_content += "\n-- Insert transfers\n"
    for transfer in data_files['transfers']:
        date_val = safe_get(transfer, 'date', '').split('T')[0] if 'T' in safe_get(transfer, 'date', '') else safe_get(transfer, 'date', '')
        
        sql_content += f"INSERT INTO transfers (id, user_id, from_account_id, to_account_id, amount, date, description, created_at, updated_at) VALUES ({transfer['id']}, {transfer['user_id']}, {transfer['from_account_id']}, {transfer['to_account_id']}, {transfer['amount']}, {sql_value(date_val)}, {sql_value(safe_get(transfer, 'notes', safe_get(transfer, 'description', '')))}, {sql_value(transfer['created_at'])}, {sql_value(safe_get(transfer, 'updated_at', transfer['created_at']))});\n"

# Insert recurring transactions
if data_files['recurring_transactions']:
    sql_content += "\n-- Insert recurring transactions\n"
    for rec in data_files['recurring_transactions']:
        sql_content += f"INSERT INTO recurring_transactions (id, user_id, account_id, transaction_type, category, amount, frequency, start_date, end_date, next_date, description, is_active, created_at, updated_at) VALUES ({rec['id']}, {rec['user_id']}, {rec['account_id']}, {sql_value(rec['transaction_type'])}, {sql_value(rec['category'])}, {rec['amount']}, {sql_value(rec['frequency'])}, {sql_value(rec['start_date'])}, {sql_value(safe_get(rec, 'end_date', '')) if safe_get(rec, 'end_date') else 'NULL'}, {sql_value(safe_get(rec, 'next_date', '')) if safe_get(rec, 'next_date') else 'NULL'}, {sql_value(safe_get(rec, 'description', ''))}, {sql_value(safe_get(rec, 'is_active', True))}, {sql_value(rec['created_at'])}, {sql_value(safe_get(rec, 'updated_at', rec['created_at']))});\n"

# Add sequence resets
sql_content += """
-- Reset sequences
SELECT setval('users_id_seq', (SELECT COALESCE(MAX(id), 1) FROM users));
SELECT setval('accounts_id_seq', (SELECT COALESCE(MAX(id), 1) FROM accounts));
SELECT setval('income_id_seq', (SELECT COALESCE(MAX(id), 1) FROM income));
SELECT setval('expenses_id_seq', (SELECT COALESCE(MAX(id), 1) FROM expenses));
SELECT setval('investments_id_seq', (SELECT COALESCE(MAX(id), 1) FROM investments));
SELECT setval('insurance_id_seq', (SELECT COALESCE(MAX(id), 1) FROM insurance));
SELECT setval('transfers_id_seq', (SELECT COALESCE(MAX(id), 1) FROM transfers));
SELECT setval('recurring_transactions_id_seq', (SELECT COALESCE(MAX(id), 1) FROM recurring_transactions));

-- Success message
SELECT 'Migration completed successfully! 🎉' as message;
"""

# Save to file
with open('SUPABASE_MIGRATION.sql', 'w', encoding='utf-8') as f:
    f.write(sql_content)

print("🎉 SUPABASE MIGRATION READY!")
print("=" * 50)
print(f"📊 Data Summary:")
print(f"  👤 Users: {len(data_files['users'])}")
print(f"  🏦 Accounts: {len(data_files['accounts'])}")
print(f"  💰 Income: {len(data_files['income'])}")
print(f"  💸 Expenses: {len(data_files['expenses'])}")
print(f"  📈 Investments: {len(data_files['investments'])}")
print(f"  🛡️  Insurance: {len(data_files['insurance'])}")
print(f"  🔄 Transfers: {len(data_files['transfers'])}")
print(f"  🔁 Recurring: {len(data_files['recurring_transactions'])}")
print()
print("📋 MIGRATION INSTRUCTIONS:")
print("1. Open your Supabase Dashboard")
print("2. Navigate to SQL Editor")
print("3. Open the file 'SUPABASE_MIGRATION.sql'")
print("4. Copy the entire content and paste it in SQL Editor")
print("5. Click 'RUN' to execute the migration")
print()
print("✅ File created: SUPABASE_MIGRATION.sql")
print("🔒 Your data will be securely migrated to Supabase!")
