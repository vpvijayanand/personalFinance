"""
Generate SQL INSERT statements from exported JSON data
"""
import json
import os
from datetime import datetime

def load_json_file(filename):
    """Load JSON data from file"""
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"⚠️  File {filename} not found")
        return []
    except json.JSONDecodeError:
        print(f"⚠️  Invalid JSON in {filename}")
        return []

def escape_sql_string(value):
    """Escape SQL string values"""
    if value is None:
        return 'NULL'
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, str):
        # Escape single quotes and backslashes
        escaped = value.replace("'", "''").replace("\\", "\\\\")
        return f"'{escaped}'"
    return f"'{str(value)}'"

def generate_insert_statements():
    """Generate SQL INSERT statements for all tables"""
    
    sql_statements = []
    sql_statements.append("-- Data Import SQL Script")
    sql_statements.append("-- Run this after creating the schema")
    sql_statements.append("")
    
    # Users table
    users = load_json_file('export_users.json')
    if users:
        sql_statements.append("-- Insert users")
        for user in users:
            sql = f"""INSERT INTO users (id, username, email, password_hash, first_name, last_name, is_active, created_at, updated_at) VALUES (
    {user['id']}, 
    {escape_sql_string(user['username'])}, 
    {escape_sql_string(user['email'])}, 
    {escape_sql_string(user['password_hash'])}, 
    {escape_sql_string(user.get('full_name', '').split(' ')[0] if user.get('full_name') else '')}, 
    {escape_sql_string(' '.join(user.get('full_name', '').split(' ')[1:]) if user.get('full_name') and len(user.get('full_name', '').split(' ')) > 1 else '')},
    {escape_sql_string(user.get('is_active_user', True))}, 
    {escape_sql_string(user['created_at'])}, 
    {escape_sql_string(user['updated_at'])}
);"""
            sql_statements.append(sql)
        sql_statements.append("")
    
    # Accounts table
    accounts = load_json_file('export_accounts.json')
    if accounts:
        sql_statements.append("-- Insert accounts")
        for account in accounts:
            # Map account types
            account_type_map = {
                'Savings Account': 'savings',
                'Credit Card': 'credit', 
                'Checking Account': 'checking',
                'Investment': 'investment',
                'Cash': 'cash'
            }
            account_type = account_type_map.get(account['account_type'], 'savings')
            
            sql = f"""INSERT INTO accounts (id, user_id, name, account_type, bank_name, account_number, current_balance, is_active, created_at, updated_at) VALUES (
    {account['id']}, 
    {account['user_id']}, 
    {escape_sql_string(account.get('bank_name', account.get('account_number_masked', '')))}, 
    '{account_type}', 
    {escape_sql_string(account.get('bank_name', ''))}, 
    {escape_sql_string(account.get('account_number', ''))}, 
    {account.get('current_balance', 0)}, 
    {escape_sql_string(account.get('is_active', True))}, 
    {escape_sql_string(account['created_at'])}, 
    {escape_sql_string(account['updated_at'])}
);"""
            sql_statements.append(sql)
        sql_statements.append("")
    
    # Income table
    income = load_json_file('export_income.json')
    if income:
        sql_statements.append("-- Insert income")
        for inc in income:
            sql = f"""INSERT INTO income (id, user_id, account_id, source, amount, date, description, is_recurring, created_at, updated_at) VALUES (
    {inc['id']}, 
    {inc['user_id']}, 
    {inc['account_id']}, 
    {escape_sql_string(inc.get('source_name', inc.get('income_type', '')))}, 
    {inc['amount']}, 
    {escape_sql_string(inc['date'])}, 
    {escape_sql_string(inc.get('notes', ''))}, 
    {escape_sql_string(inc.get('frequency', 'Monthly') == 'Monthly')}, 
    {escape_sql_string(inc['created_at'])}, 
    {escape_sql_string(inc['updated_at'])}
);"""
            sql_statements.append(sql)
        sql_statements.append("")
    
    # Expenses table
    expenses = load_json_file('export_expenses.json')
    if expenses:
        sql_statements.append("-- Insert expenses")
        for expense in expenses:
            sql = f"""INSERT INTO expenses (id, user_id, account_id, category, amount, date, description, is_recurring, created_at, updated_at) VALUES (
    {expense['id']}, 
    {expense['user_id']}, 
    {expense['account_id']}, 
    {escape_sql_string(expense.get('vendor_name', 'General'))}, 
    {expense['amount']}, 
    {escape_sql_string(expense['date'])}, 
    {escape_sql_string(expense.get('description', ''))}, 
    {escape_sql_string(expense.get('is_recurring', False))}, 
    {escape_sql_string(expense['created_at'])}, 
    {escape_sql_string(expense['updated_at'])}
);"""
            sql_statements.append(sql)
        sql_statements.append("")
    
    # Investments table
    investments = load_json_file('export_investments.json')
    if investments:
        sql_statements.append("-- Insert investments")
        for inv in investments:
            # Handle investment type mapping
            inv_type = inv.get('investment_type', 'Stock')
            if inv_type not in ['Stock', 'Mutual Fund', 'ETF', 'Bond', 'Fixed Deposit', 'PPF', 'ELSS', 'NPS', 'Real Estate', 'Gold', 'Private Chit']:
                inv_type = 'Stock'
            
            sql = f"""INSERT INTO investments (id, user_id, account_id, investment_name, investment_type, symbol, quantity, purchase_price, current_price, purchase_date, maturity_date, interest_rate, chit_value, monthly_installment, total_months, months_paid, chit_organizer, description, created_at, updated_at) VALUES (
    {inv['id']}, 
    {inv['user_id']}, 
    {inv.get('account_id', 'NULL')}, 
    {escape_sql_string(inv['investment_name'])}, 
    '{inv_type}', 
    {escape_sql_string(inv.get('symbol', ''))}, 
    {inv.get('quantity', 'NULL')}, 
    {inv.get('purchase_price', 'NULL')}, 
    {inv.get('current_price', 'NULL')}, 
    {escape_sql_string(inv.get('purchase_date', '')) if inv.get('purchase_date') else 'NULL'}, 
    {escape_sql_string(inv.get('maturity_date', '')) if inv.get('maturity_date') else 'NULL'}, 
    {inv.get('interest_rate', 'NULL')}, 
    {inv.get('chit_value', 'NULL')}, 
    {inv.get('monthly_installment', 'NULL')}, 
    {inv.get('total_months', 'NULL')}, 
    {inv.get('months_paid', 0)}, 
    {escape_sql_string(inv.get('chit_organizer', ''))}, 
    {escape_sql_string(inv.get('description', ''))}, 
    {escape_sql_string(inv['created_at'])}, 
    {escape_sql_string(inv['updated_at'])}
);"""
            sql_statements.append(sql)
        sql_statements.append("")
    
    # Insurance table
    insurance = load_json_file('export_insurance.json')
    if insurance:
        sql_statements.append("-- Insert insurance")
        for ins in insurance:
            # Map insurance types
            ins_type_map = {
                'Personal Term Insurance': 'Term Life',
                'LIC Policy': 'Life',
                'Car Insurance': 'Vehicle',
                'Two Wheeler Insurance': 'Vehicle'
            }
            ins_type = ins_type_map.get(ins.get('insurance_type', 'Life'), 'Life')
            
            # Map frequency
            freq_map = {
                'Annual': 'yearly',
                'Monthly': 'monthly',
                'Quarterly': 'quarterly'
            }
            frequency = freq_map.get(ins.get('premium_frequency', 'yearly'), 'yearly')
            
            sql = f"""INSERT INTO insurance (id, user_id, policy_name, insurance_type, policy_number, premium_amount, sum_assured, premium_frequency, start_date, end_date, nominee, description, created_at, updated_at) VALUES (
    {ins['id']}, 
    {ins['user_id']}, 
    {escape_sql_string(ins['policy_name'])}, 
    '{ins_type}', 
    {escape_sql_string(ins.get('policy_number', ''))}, 
    {ins.get('premium_amount', 'NULL')}, 
    {ins.get('sum_assured', 'NULL')}, 
    '{frequency}', 
    {escape_sql_string(ins.get('start_date', '')) if ins.get('start_date') else 'NULL'}, 
    {escape_sql_string(ins.get('end_date', '')) if ins.get('end_date') else 'NULL'}, 
    {escape_sql_string(ins.get('nominee', ''))}, 
    {escape_sql_string(ins.get('description', ''))}, 
    {escape_sql_string(ins['created_at'])}, 
    {escape_sql_string(ins['updated_at'])}
);"""
            sql_statements.append(sql)
        sql_statements.append("")
    
    # Transfers table
    transfers = load_json_file('export_transfers.json')
    if transfers:
        sql_statements.append("-- Insert transfers")
        for transfer in transfers:
            sql = f"""INSERT INTO transfers (id, user_id, from_account_id, to_account_id, amount, date, description, created_at, updated_at) VALUES (
    {transfer['id']}, 
    {transfer['user_id']}, 
    {transfer['from_account_id']}, 
    {transfer['to_account_id']}, 
    {transfer['amount']}, 
    {escape_sql_string(transfer['date'])}, 
    {escape_sql_string(transfer.get('description', ''))}, 
    {escape_sql_string(transfer['created_at'])}, 
    {escape_sql_string(transfer['updated_at'])}
);"""
            sql_statements.append(sql)
        sql_statements.append("")
    
    # Recurring transactions table
    recurring = load_json_file('export_recurring_transactions.json')
    if recurring:
        sql_statements.append("-- Insert recurring transactions")
        for rec in recurring:
            sql = f"""INSERT INTO recurring_transactions (id, user_id, account_id, transaction_type, category, amount, frequency, start_date, end_date, next_date, description, is_active, created_at, updated_at) VALUES (
    {rec['id']}, 
    {rec['user_id']}, 
    {rec['account_id']}, 
    {escape_sql_string(rec['transaction_type'])}, 
    {escape_sql_string(rec['category'])}, 
    {rec['amount']}, 
    {escape_sql_string(rec['frequency'])}, 
    {escape_sql_string(rec['start_date'])}, 
    {escape_sql_string(rec.get('end_date', '')) if rec.get('end_date') else 'NULL'}, 
    {escape_sql_string(rec.get('next_date', '')) if rec.get('next_date') else 'NULL'}, 
    {escape_sql_string(rec.get('description', ''))}, 
    {escape_sql_string(rec.get('is_active', True))}, 
    {escape_sql_string(rec['created_at'])}, 
    {escape_sql_string(rec['updated_at'])}
);"""
            sql_statements.append(sql)
        sql_statements.append("")
    
    # Reset sequences
    sql_statements.append("-- Reset sequence values")
    sql_statements.append("SELECT setval('users_id_seq', (SELECT COALESCE(MAX(id), 1) FROM users));")
    sql_statements.append("SELECT setval('accounts_id_seq', (SELECT COALESCE(MAX(id), 1) FROM accounts));")
    sql_statements.append("SELECT setval('income_id_seq', (SELECT COALESCE(MAX(id), 1) FROM income));")
    sql_statements.append("SELECT setval('expenses_id_seq', (SELECT COALESCE(MAX(id), 1) FROM expenses));")
    sql_statements.append("SELECT setval('investments_id_seq', (SELECT COALESCE(MAX(id), 1) FROM investments));")
    sql_statements.append("SELECT setval('insurance_id_seq', (SELECT COALESCE(MAX(id), 1) FROM insurance));")
    sql_statements.append("SELECT setval('transfers_id_seq', (SELECT COALESCE(MAX(id), 1) FROM transfers));")
    sql_statements.append("SELECT setval('recurring_transactions_id_seq', (SELECT COALESCE(MAX(id), 1) FROM recurring_transactions));")
    sql_statements.append("")
    sql_statements.append("-- Data import completed successfully! 🎉")
    
    return sql_statements

def main():
    print("🚀 Generating SQL Import Script...")
    print("=" * 50)
    
    sql_statements = generate_insert_statements()
    
    # Write to file
    with open('supabase_data_import.sql', 'w', encoding='utf-8') as f:
        f.write('\n'.join(sql_statements))
    
    print("✅ SQL import script generated: supabase_data_import.sql")
    print(f"📊 Generated {len([s for s in sql_statements if s.startswith('INSERT')])} INSERT statements")
    
    print("\n📋 Next Steps:")
    print("1. Run supabase_schema.sql in Supabase SQL Editor to create tables")
    print("2. Run supabase_data_import.sql in Supabase SQL Editor to import data")
    print("3. Update your Flask app's .env to use Supabase connection details")
    print("4. Test your application with the cloud database")

if __name__ == "__main__":
    main()
