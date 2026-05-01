"""
Final SQL migration script - handles all field mappings correctly
"""
import json

def safe_str(value):
    """Safely convert value to SQL string"""
    if value is None:
        return 'NULL'
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, (int, float)):
        return str(value)
    # Escape single quotes
    return f"'{str(value).replace(chr(39), chr(39)+chr(39))}'"

def load_json_safe(filename):
    """Load JSON file safely"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

print("🚀 Creating final Supabase migration script...")

# Load all data
users = load_json_safe('export_users.json')
accounts = load_json_safe('export_accounts.json') 
income = load_json_safe('export_income.json')
expenses = load_json_safe('export_expenses.json')
investments = load_json_safe('export_investments.json')
insurance = load_json_safe('export_insurance.json')
transfers = load_json_safe('export_transfers.json')
recurring = load_json_safe('export_recurring_transactions.json')

# Start building SQL
sql_lines = [
    "-- Complete Supabase Migration Script",
    "-- Run this in Supabase Dashboard > SQL Editor",
    "",
    "-- Create custom types",
    "CREATE TYPE user_role AS ENUM ('user', 'admin');",
    "CREATE TYPE account_type AS ENUM ('savings', 'checking', 'credit', 'investment', 'cash');", 
    "CREATE TYPE transaction_frequency AS ENUM ('daily', 'weekly', 'monthly', 'quarterly', 'yearly');",
    "CREATE TYPE investment_type AS ENUM ('Stock', 'Mutual Fund', 'ETF', 'Bond', 'Fixed Deposit', 'PPF', 'ELSS', 'NPS', 'Real Estate', 'Gold', 'Private Chit');",
    "CREATE TYPE insurance_type AS ENUM ('Life', 'Health', 'Vehicle', 'Home', 'Travel', 'Term Life');",
    "",
    "-- Drop existing tables",
    "DROP TABLE IF EXISTS recurring_transactions CASCADE;",
    "DROP TABLE IF EXISTS transfers CASCADE;",
    "DROP TABLE IF EXISTS insurance CASCADE;", 
    "DROP TABLE IF EXISTS investments CASCADE;",
    "DROP TABLE IF EXISTS expenses CASCADE;",
    "DROP TABLE IF EXISTS income CASCADE;",
    "DROP TABLE IF EXISTS accounts CASCADE;",
    "DROP TABLE IF EXISTS users CASCADE;",
    "",
    "-- Create tables",
    """CREATE TABLE users (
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
);""",
    "",
    """CREATE TABLE accounts (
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
);""",
    "",
    """CREATE TABLE income (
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
);""",
    "",
    """CREATE TABLE expenses (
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
);""",
    "",
    """CREATE TABLE investments (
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
);""",
    "",
    """CREATE TABLE insurance (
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
);""",
    "",
    """CREATE TABLE transfers (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    from_account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    to_account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    amount DECIMAL(15, 2) NOT NULL CHECK (amount > 0),
    date DATE NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);""",
    "",
    """CREATE TABLE recurring_transactions (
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
);""",
    "",
    "-- Insert data",
    ""
]

# Insert users
if users:
    sql_lines.append("-- Users data")
    for user in users:
        full_name = user.get('full_name', '').split(' ')
        first_name = full_name[0] if full_name else ''
        last_name = ' '.join(full_name[1:]) if len(full_name) > 1 else ''
        
        sql_lines.append(f"INSERT INTO users (id, username, email, password_hash, first_name, last_name, is_active, created_at, updated_at) VALUES ({user['id']}, {safe_str(user['username'])}, {safe_str(user['email'])}, {safe_str(user['password_hash'])}, {safe_str(first_name)}, {safe_str(last_name)}, {safe_str(user.get('is_active_user', True))}, {safe_str(user['created_at'])}, {safe_str(user['updated_at'])});")
    sql_lines.append("")

# Insert accounts  
if accounts:
    sql_lines.append("-- Accounts data")
    for acc in accounts:
        type_map = {'Savings Account': 'savings', 'Credit Card': 'credit', 'Checking Account': 'checking', 'Investment': 'investment', 'Cash': 'cash'}
        acc_type = type_map.get(acc['account_type'], 'savings')
        name = acc.get('bank_name', acc.get('account_number_masked', 'Account'))
        
        sql_lines.append(f"INSERT INTO accounts (id, user_id, name, account_type, bank_name, account_number, current_balance, is_active, created_at, updated_at) VALUES ({acc['id']}, {acc['user_id']}, {safe_str(name)}, '{acc_type}', {safe_str(acc.get('bank_name', ''))}, {safe_str(acc.get('account_number', ''))}, {acc.get('current_balance', 0)}, {safe_str(acc.get('is_active', True))}, {safe_str(acc['created_at'])}, {safe_str(acc['updated_at'])});")
    sql_lines.append("")

# Insert income
if income:
    sql_lines.append("-- Income data") 
    for inc in income:
        source = inc.get('source_name', inc.get('income_type', 'Income'))
        description = inc.get('notes', inc.get('description', ''))
        is_recurring = inc.get('frequency', '') == 'Monthly'
        
        sql_lines.append(f"INSERT INTO income (id, user_id, account_id, source, amount, date, description, is_recurring, created_at, updated_at) VALUES ({inc['id']}, {inc['user_id']}, {inc['account_id']}, {safe_str(source)}, {inc['amount']}, {safe_str(inc['date'])}, {safe_str(description)}, {safe_str(is_recurring)}, {safe_str(inc['created_at'])}, {safe_str(inc['updated_at'])});")
    sql_lines.append("")

# Insert expenses
if expenses:
    sql_lines.append("-- Expenses data")
    for exp in expenses:
        category = exp.get('vendor_name', 'General Expense')
        
        sql_lines.append(f"INSERT INTO expenses (id, user_id, account_id, category, amount, date, description, is_recurring, created_at, updated_at) VALUES ({exp['id']}, {exp['user_id']}, {exp['account_id']}, {safe_str(category)}, {exp['amount']}, {safe_str(exp['date'])}, {safe_str(exp.get('description', ''))}, {safe_str(exp.get('is_recurring', False))}, {safe_str(exp['created_at'])}, {safe_str(exp['updated_at'])});")
    sql_lines.append("")

# Insert investments
if investments:
    sql_lines.append("-- Investments data")
    for inv in investments:
        name = inv.get('name', 'Investment') 
        inv_type = inv.get('investment_type', 'Stock')
        
        sql_lines.append(f"INSERT INTO investments (id, user_id, account_id, investment_name, investment_type, symbol, quantity, purchase_price, current_price, purchase_date, maturity_date, interest_rate, chit_value, monthly_installment, total_months, months_paid, chit_organizer, description, created_at, updated_at) VALUES ({inv['id']}, {inv['user_id']}, NULL, {safe_str(name)}, '{inv_type}', {safe_str(inv.get('symbol', ''))}, {inv.get('quantity', 'NULL')}, {inv.get('buy_price', 'NULL')}, {inv.get('current_price', 'NULL')}, {safe_str(inv.get('buy_date', '')) if inv.get('buy_date') else 'NULL'}, {safe_str(inv.get('maturity_date', '')) if inv.get('maturity_date') else 'NULL'}, {inv.get('interest_rate', 'NULL')}, NULL, NULL, NULL, 0, '', '', {safe_str(inv['created_at'])}, {safe_str(inv['updated_at'])});")
    sql_lines.append("")

# Insert insurance
if insurance:
    sql_lines.append("-- Insurance data")
    for ins in insurance:
        type_map = {'Whole Life': 'Life', 'Personal Term Insurance': 'Term Life', 'LIC Policy': 'Life', 'Car Insurance': 'Vehicle', 'Two Wheeler Insurance': 'Vehicle'}
        ins_type = type_map.get(ins.get('insurance_type', ''), 'Life')
        freq_map = {'Annual': 'yearly', 'Monthly': 'monthly', 'Quarterly': 'quarterly'}
        frequency = freq_map.get(ins.get('premium_frequency', 'yearly'), 'yearly')
        policy_name = ins.get('provider_name', 'Insurance Policy')
        nominee = ins.get('nominee_name', ins.get('nominee', ''))
        
        sql_lines.append(f"INSERT INTO insurance (id, user_id, policy_name, insurance_type, policy_number, premium_amount, sum_assured, premium_frequency, start_date, end_date, nominee, description, created_at, updated_at) VALUES ({ins['id']}, {ins['user_id']}, {safe_str(policy_name)}, '{ins_type}', {safe_str(ins.get('policy_number', ''))}, {ins.get('premium_amount', 'NULL')}, {ins.get('coverage_amount', 'NULL')}, '{frequency}', {safe_str(ins.get('start_date', '')) if ins.get('start_date') else 'NULL'}, {safe_str(ins.get('end_date', '')) if ins.get('end_date') else 'NULL'}, {safe_str(nominee)}, {safe_str(ins.get('key_benefits', ''))}, {safe_str(ins['created_at'])}, {safe_str(ins['updated_at'])});")
    sql_lines.append("")

# Insert transfers
if transfers:
    sql_lines.append("-- Transfers data")
    for transfer in transfers:
        sql_lines.append(f"INSERT INTO transfers (id, user_id, from_account_id, to_account_id, amount, date, description, created_at, updated_at) VALUES ({transfer['id']}, {transfer['user_id']}, {transfer['from_account_id']}, {transfer['to_account_id']}, {transfer['amount']}, {safe_str(transfer['date'])}, {safe_str(transfer.get('description', ''))}, {safe_str(transfer['created_at'])}, {safe_str(transfer['updated_at'])});")
    sql_lines.append("")

# Insert recurring transactions
if recurring:
    sql_lines.append("-- Recurring transactions data")
    for rec in recurring:
        sql_lines.append(f"INSERT INTO recurring_transactions (id, user_id, account_id, transaction_type, category, amount, frequency, start_date, end_date, next_date, description, is_active, created_at, updated_at) VALUES ({rec['id']}, {rec['user_id']}, {rec['account_id']}, {safe_str(rec['transaction_type'])}, {safe_str(rec['category'])}, {rec['amount']}, {safe_str(rec['frequency'])}, {safe_str(rec['start_date'])}, {safe_str(rec.get('end_date', '')) if rec.get('end_date') else 'NULL'}, {safe_str(rec.get('next_date', '')) if rec.get('next_date') else 'NULL'}, {safe_str(rec.get('description', ''))}, {safe_str(rec.get('is_active', True))}, {safe_str(rec['created_at'])}, {safe_str(rec['updated_at'])});")
    sql_lines.append("")

# Reset sequences
sql_lines.extend([
    "-- Reset sequence values",
    "SELECT setval('users_id_seq', (SELECT COALESCE(MAX(id), 1) FROM users));",
    "SELECT setval('accounts_id_seq', (SELECT COALESCE(MAX(id), 1) FROM accounts));", 
    "SELECT setval('income_id_seq', (SELECT COALESCE(MAX(id), 1) FROM income));",
    "SELECT setval('expenses_id_seq', (SELECT COALESCE(MAX(id), 1) FROM expenses));",
    "SELECT setval('investments_id_seq', (SELECT COALESCE(MAX(id), 1) FROM investments));",
    "SELECT setval('insurance_id_seq', (SELECT COALESCE(MAX(id), 1) FROM insurance));",
    "SELECT setval('transfers_id_seq', (SELECT COALESCE(MAX(id), 1) FROM transfers));",
    "SELECT setval('recurring_transactions_id_seq', (SELECT COALESCE(MAX(id), 1) FROM recurring_transactions));",
    "",
    "-- Success message",
    "SELECT 'Migration completed successfully! 🎉' as status;"
])

# Write to file
with open('supabase_migration_final.sql', 'w', encoding='utf-8') as f:
    f.write('\n'.join(sql_lines))

print("✅ Generated: supabase_migration_final.sql")
print(f"📊 Summary:")
print(f"  Users: {len(users)}")
print(f"  Accounts: {len(accounts)}")
print(f"  Income: {len(income)}")
print(f"  Expenses: {len(expenses)}")
print(f"  Investments: {len(investments)}")
print(f"  Insurance: {len(insurance)}")
print(f"  Transfers: {len(transfers)}")
print(f"  Recurring: {len(recurring)}")
print("")
print("🎯 Next Steps:")
print("1. Open your Supabase Dashboard")
print("2. Go to SQL Editor")
print("3. Copy and paste the contents of supabase_migration_final.sql")
print("4. Click 'Run' to execute the migration")
print("5. Your financial data will be imported into Supabase!")
