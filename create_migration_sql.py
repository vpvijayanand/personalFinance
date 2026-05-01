"""
Simple SQL generator for Supabase migration
"""
import json

def load_data():
    """Load all exported data"""
    data = {}
    files = ['users', 'accounts', 'income', 'expenses', 'investments', 'insurance', 'transfers', 'recurring_transactions']
    
    for file in files:
        try:
            with open(f'export_{file}.json', 'r') as f:
                data[file] = json.load(f)
        except FileNotFoundError:
            data[file] = []
    
    return data

def generate_sql():
    """Generate complete SQL script"""
    data = load_data()
    
    sql = """-- Complete Supabase Migration Script
-- Run this in Supabase SQL Editor

-- 1. Create Schema (run this first)
CREATE TYPE user_role AS ENUM ('user', 'admin');
CREATE TYPE account_type AS ENUM ('savings', 'checking', 'credit', 'investment', 'cash');
CREATE TYPE transaction_frequency AS ENUM ('daily', 'weekly', 'monthly', 'quarterly', 'yearly');
CREATE TYPE investment_type AS ENUM ('Stock', 'Mutual Fund', 'ETF', 'Bond', 'Fixed Deposit', 'PPF', 'ELSS', 'NPS', 'Real Estate', 'Gold', 'Private Chit');
CREATE TYPE insurance_type AS ENUM ('Life', 'Health', 'Vehicle', 'Home', 'Travel', 'Term Life');

DROP TABLE IF EXISTS recurring_transactions CASCADE;
DROP TABLE IF EXISTS transfers CASCADE; 
DROP TABLE IF EXISTS insurance CASCADE;
DROP TABLE IF EXISTS investments CASCADE;
DROP TABLE IF EXISTS expenses CASCADE;
DROP TABLE IF EXISTS income CASCADE;
DROP TABLE IF EXISTS accounts CASCADE;
DROP TABLE IF EXISTS users CASCADE;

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

-- 2. Insert Data
"""

    # Users
    for user in data['users']:
        name_parts = user.get('full_name', '').split(' ') if user.get('full_name') else ['', '']
        first_name = name_parts[0] if len(name_parts) > 0 else ''
        last_name = ' '.join(name_parts[1:]) if len(name_parts) > 1 else ''
        
        sql += f"""INSERT INTO users (id, username, email, password_hash, first_name, last_name, is_active, created_at, updated_at) VALUES 
({user['id']}, '{user['username']}', '{user['email']}', '{user['password_hash']}', '{first_name}', '{last_name}', {str(user.get('is_active_user', True)).lower()}, '{user['created_at']}', '{user['updated_at']}');
"""

    # Accounts  
    for acc in data['accounts']:
        acc_type_map = {'Savings Account': 'savings', 'Credit Card': 'credit', 'Checking Account': 'checking', 'Investment': 'investment', 'Cash': 'cash'}
        acc_type = acc_type_map.get(acc['account_type'], 'savings')
        name = acc.get('bank_name', acc.get('account_number_masked', 'Account'))
        
        sql += f"""INSERT INTO accounts (id, user_id, name, account_type, bank_name, account_number, current_balance, is_active, created_at, updated_at) VALUES 
({acc['id']}, {acc['user_id']}, '{name}', '{acc_type}', '{acc.get('bank_name', '')}', '{acc.get('account_number', '')}', {acc.get('current_balance', 0)}, {str(acc.get('is_active', True)).lower()}, '{acc['created_at']}', '{acc['updated_at']}');
"""

    # Income
    for inc in data['income']:
        source = inc.get('source_name', inc.get('income_type', 'Income'))
        description = inc.get('notes', '')
        is_recurring = 'true' if inc.get('frequency', '') == 'Monthly' else 'false'
        
        sql += f"""INSERT INTO income (id, user_id, account_id, source, amount, date, description, is_recurring, created_at, updated_at) VALUES 
({inc['id']}, {inc['user_id']}, {inc['account_id']}, '{source}', {inc['amount']}, '{inc['date']}', '{description}', {is_recurring}, '{inc['created_at']}', '{inc['updated_at']}');
"""

    # Expenses
    for exp in data['expenses']:
        category = exp.get('vendor_name', 'General')
        sql += f"""INSERT INTO expenses (id, user_id, account_id, category, amount, date, description, is_recurring, created_at, updated_at) VALUES 
({exp['id']}, {exp['user_id']}, {exp['account_id']}, '{category}', {exp['amount']}, '{exp['date']}', '{exp.get('description', '')}', {str(exp.get('is_recurring', False)).lower()}, '{exp['created_at']}', '{exp['updated_at']}');
"""

    # Investments
    for inv in data['investments']:
        name = inv.get('name', 'Investment')
        inv_type = inv.get('investment_type', 'Stock')
        symbol = inv.get('symbol', '')
        quantity = inv.get('quantity') if inv.get('quantity') else 'NULL'
        buy_price = inv.get('buy_price') if inv.get('buy_price') else 'NULL'
        current_price = inv.get('current_price') if inv.get('current_price') else 'NULL'
        buy_date = f"'{inv['buy_date']}'" if inv.get('buy_date') else 'NULL'
        maturity_date = f"'{inv['maturity_date']}'" if inv.get('maturity_date') else 'NULL'
        interest_rate = inv.get('interest_rate', 0) if inv.get('interest_rate') else 'NULL'
        
        sql += f"""INSERT INTO investments (id, user_id, account_id, investment_name, investment_type, symbol, quantity, purchase_price, current_price, purchase_date, maturity_date, interest_rate, chit_value, monthly_installment, total_months, months_paid, chit_organizer, description, created_at, updated_at) VALUES 
({inv['id']}, {inv['user_id']}, NULL, '{name}', '{inv_type}', '{symbol}', {quantity}, {buy_price}, {current_price}, {buy_date}, {maturity_date}, {interest_rate}, NULL, NULL, NULL, 0, '', '', '{inv['created_at']}', '{inv['updated_at']}');
"""

    # Insurance
    for ins in data['insurance']:
        ins_type_map = {'Personal Term Insurance': 'Term Life', 'LIC Policy': 'Life', 'Car Insurance': 'Vehicle', 'Two Wheeler Insurance': 'Vehicle'}
        ins_type = ins_type_map.get(ins.get('insurance_type', ''), 'Life')
        freq_map = {'Annual': 'yearly', 'Monthly': 'monthly', 'Quarterly': 'quarterly'}
        frequency = freq_map.get(ins.get('premium_frequency', 'yearly'), 'yearly')
        
        sql += f"""INSERT INTO insurance (id, user_id, policy_name, insurance_type, policy_number, premium_amount, sum_assured, premium_frequency, start_date, end_date, nominee, description, created_at, updated_at) VALUES 
({ins['id']}, {ins['user_id']}, '{ins['policy_name']}', '{ins_type}', '{ins.get('policy_number', '')}', {ins.get('premium_amount', 'NULL')}, {ins.get('sum_assured', 'NULL')}, '{frequency}', '{ins.get('start_date', '')}', '{ins.get('end_date', '')}', '{ins.get('nominee', '')}', '{ins.get('description', '')}', '{ins['created_at']}', '{ins['updated_at']}');
"""

    # Transfers
    for transfer in data['transfers']:
        sql += f"""INSERT INTO transfers (id, user_id, from_account_id, to_account_id, amount, date, description, created_at, updated_at) VALUES 
({transfer['id']}, {transfer['user_id']}, {transfer['from_account_id']}, {transfer['to_account_id']}, {transfer['amount']}, '{transfer['date']}', '{transfer.get('description', '')}', '{transfer['created_at']}', '{transfer['updated_at']}');
"""

    # Recurring transactions
    for rec in data['recurring_transactions']:
        sql += f"""INSERT INTO recurring_transactions (id, user_id, account_id, transaction_type, category, amount, frequency, start_date, end_date, next_date, description, is_active, created_at, updated_at) VALUES 
({rec['id']}, {rec['user_id']}, {rec['account_id']}, '{rec['transaction_type']}', '{rec['category']}', {rec['amount']}, '{rec['frequency']}', '{rec['start_date']}', {f"'{rec['end_date']}'" if rec.get('end_date') else 'NULL'}, {f"'{rec['next_date']}'" if rec.get('next_date') else 'NULL'}, '{rec.get('description', '')}', {str(rec.get('is_active', True)).lower()}, '{rec['created_at']}', '{rec['updated_at']}');
"""

    # Reset sequences
    sql += """
-- Reset sequences
SELECT setval('users_id_seq', (SELECT COALESCE(MAX(id), 1) FROM users));
SELECT setval('accounts_id_seq', (SELECT COALESCE(MAX(id), 1) FROM accounts));
SELECT setval('income_id_seq', (SELECT COALESCE(MAX(id), 1) FROM income));
SELECT setval('expenses_id_seq', (SELECT COALESCE(MAX(id), 1) FROM expenses));
SELECT setval('investments_id_seq', (SELECT COALESCE(MAX(id), 1) FROM investments));
SELECT setval('insurance_id_seq', (SELECT COALESCE(MAX(id), 1) FROM insurance));
SELECT setval('transfers_id_seq', (SELECT COALESCE(MAX(id), 1) FROM transfers));
SELECT setval('recurring_transactions_id_seq', (SELECT COALESCE(MAX(id), 1) FROM recurring_transactions));

-- Migration completed! 🎉
SELECT 'Migration completed successfully!' as status;
"""
    
    return sql

# Generate and save
print("🚀 Generating complete Supabase migration SQL...")
sql_content = generate_sql()

with open('complete_supabase_migration.sql', 'w', encoding='utf-8') as f:
    f.write(sql_content)

print("✅ Generated: complete_supabase_migration.sql")
print("📋 Instructions:")
print("1. Open Supabase Dashboard > SQL Editor")
print("2. Copy and paste the contents of complete_supabase_migration.sql")
print("3. Click 'Run' to execute the migration")
print("4. Your data will be imported into Supabase!")
