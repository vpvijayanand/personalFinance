"""Add P.Vijayanand's bank accounts."""
from app import create_app
from models import db, Account

app = create_app()

with app.app_context():
    # Check admin user id
    from models import User
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        print("Admin user not found!")
        exit(1)

    uid = admin.id

    # --- KVB Account ---
    existing_kvb = Account.query.filter_by(account_number='1143155000159764').first()
    if not existing_kvb:
        kvb = Account(
            user_id=uid,
            bank_name='Karur Vysya Bank (KVB)',
            account_number='1143155000159764',
            ifsc_code='KVBL0001143',
            account_type='Savings',
            current_balance=0.0,
            notes='Branch: Karur Central | Account Holder: P.Vijayanand',
        )
        kvb.mask_account_number()
        db.session.add(kvb)
        print("✓ KVB account added (1143155000159764)")
    else:
        print("✓ KVB account already exists")

    # --- ICICI Account ---
    existing_icici = Account.query.filter_by(account_number='607201074773').first()
    if not existing_icici:
        icici = Account(
            user_id=uid,
            bank_name='ICICI Bank',
            account_number='607201074773',
            ifsc_code='ICIC0006072',
            account_type='Savings',
            current_balance=0.0,
            notes='Branch: Karur | Account Holder: P.Vijayanand',
        )
        icici.mask_account_number()
        db.session.add(icici)
        print("✓ ICICI account added (607201074773)")
    else:
        print("✓ ICICI account already exists")

    db.session.commit()
    print("\nDone! Both accounts are now available in the app.")
