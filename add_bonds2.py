"""One-time script to add additional bond investments."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models import db, Investment, InvestmentType, User
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta

app = create_app()

bonds = [
    # (name, ytm%, current_value, invested, maturity_date)
    ('MoneyBoxx', 11.8, 15079, 20228, date.today() + timedelta(days=22)),
    ('Muthoot MCred II', 11.25, 9926, 9749, date.today() + relativedelta(months=11)),
]

with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        print('❌ Admin user not found!')
        sys.exit(1)

    added = 0
    for name, ytm, current_val, invested, maturity in bonds:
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
            sector='NBFC / Finance',
            broker_name='Groww',
            notes=f'YTM: {ytm}%, Maturity: {maturity.strftime("%d %b %Y")}',
        )
        db.session.add(inv)
        added += 1
        print(f'  ✅ {name} (YTM: {ytm}%, Invested: ₹{invested:,}, Current: ₹{current_val:,}, Maturity: {maturity.strftime("%d %b %Y")})')

    db.session.commit()
    print(f'\n✅ Done! Added {added} bonds.')
