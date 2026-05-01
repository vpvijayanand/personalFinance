"""One-time script to seed bond investment data."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models import db, Investment, InvestmentType, User
from datetime import date
from dateutil.relativedelta import relativedelta

app = create_app()

# (name, ytm%, current_value, invested, tenure_left_months)
bonds = [
    ('Manba Finance', 11.5, 10044, 9957, 24),       # 1y 12m = 24 months
    ('Navi Finserv', 11.0, 10083, 9957, 10),         # 10m
    ('Berar Finance', 11.5, 10137, 10086, 17),       # 1y 5m = 17 months
    ('Keertana Finserv', 12.0, 21133, 20350, 12),    # 1y = 12 months
    ('IIFL Samasta', 10.75, 49643, 49325, 2),        # ~1m 27d ≈ 2 months
    ('Muthoot MCred', 11.5, 9875, 9680, 19),         # 1y 7m = 19 months
]

with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        print('❌ Admin user not found!')
        sys.exit(1)

    added = 0
    skipped = 0
    for name, ytm, current_val, invested, tenure_months in bonds:
        existing = Investment.query.filter_by(user_id=admin.id, name=name, investment_type=InvestmentType.BOND).first()
        if existing:
            print(f'  ⏭ {name} already exists, skipping')
            skipped += 1
            continue

        maturity = date.today() + relativedelta(months=tenure_months)

        inv = Investment(
            user_id=admin.id,
            investment_type=InvestmentType.BOND,
            name=name,
            symbol='BOND',
            quantity=1,
            buy_price=invested,
            current_price=current_val,
            buy_date=date.today(),
            maturity_date=maturity,
            interest_rate=ytm,
            duration_months=tenure_months,
            sector='NBFC / Finance',
            broker_name='Groww',
            notes=f'YTM: {ytm}%, Tenure left: {tenure_months}m, Maturity: {maturity.strftime("%d %b %Y")}',
        )
        db.session.add(inv)
        added += 1
        print(f'  ✅ {name} (YTM: {ytm}%, Invested: ₹{invested:,}, Current: ₹{current_val:,}, Maturity: {maturity.strftime("%d %b %Y")})')

    db.session.commit()
    print(f'\n✅ Done! Added {added} bonds, skipped {skipped}.')
