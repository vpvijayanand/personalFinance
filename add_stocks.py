"""One-time script to seed stock/ETF investment data."""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models import db, Investment, InvestmentType, User
from datetime import date

app = create_app()

stocks = [
    # (symbol, name, type, quantity, avg_cost, ltp, sector)
    ('CIPLA', 'Cipla Ltd', InvestmentType.STOCK, 13, 1323.49, 1224.20, 'Pharma'),
    ('GOLDBEES', 'Nippon India ETF Gold BeES', InvestmentType.GOLD, 100, 105.13, 121.19, 'Gold ETF'),
    ('HDFCBANK', 'HDFC Bank Ltd', InvestmentType.STOCK, 10, 741.25, 731.80, 'Banking'),
    ('HDFCSML250', 'HDFC Nifty Smallcap 250 ETF', InvestmentType.MUTUAL_FUND, 10, 172.50, 144.00, 'Smallcap ETF'),
    ('IDFCFIRSTB', 'IDFC First Bank Ltd', InvestmentType.STOCK, 25, 60.39, 58.85, 'Banking'),
    ('INDHOTEL', 'Indian Hotels Company Ltd', InvestmentType.STOCK, 10, 662.08, 570.95, 'Hotels'),
    ('ITBEES', 'Nippon India ETF Nifty IT', InvestmentType.MUTUAL_FUND, 118, 38.61, 31.99, 'IT ETF'),
    ('ITC', 'ITC Ltd', InvestmentType.STOCK, 170, 328.34, 287.70, 'FMCG'),
    ('KTKBANK', 'Karnataka Bank Ltd', InvestmentType.STOCK, 50, 187.89, 222.96, 'Banking'),
    ('MANAPPURAM', 'Manappuram Finance Ltd', InvestmentType.STOCK, 10, 275.39, 251.10, 'NBFC'),
    ('MIDCAPETF', 'Nippon India ETF Nifty Midcap 150', InvestmentType.MUTUAL_FUND, 60, 22.02, 19.82, 'Midcap ETF'),
    ('NXST-RR', 'Nexus Select Trust REIT', InvestmentType.OTHER, 23, 159.53, 150.79, 'REIT'),
    ('SOUTHBANK', 'South Indian Bank Ltd', InvestmentType.STOCK, 125, 30.84, 34.22, 'Banking'),
    ('SUNPHARMA', 'Sun Pharmaceutical Industries', InvestmentType.STOCK, 2, 1597.05, 1757.35, 'Pharma'),
    ('TATACAP', 'Tata Capital Financial Services', InvestmentType.STOCK, 60, 322.92, 305.45, 'NBFC'),
    ('TATACONSUM', 'Tata Consumer Products Ltd', InvestmentType.STOCK, 1, 1172.10, 1014.80, 'FMCG'),
    ('TATASTEEL', 'Tata Steel Ltd', InvestmentType.STOCK, 10, 170.88, 191.86, 'Steel'),
    ('TCS', 'Tata Consultancy Services', InvestmentType.STOCK, 10, 2569.22, 2359.05, 'IT'),
    ('TITAN', 'Titan Company Ltd', InvestmentType.STOCK, 1, 3780.00, 3952.10, 'Consumer'),
    ('TMCV', 'Tata Motors - DVR/CV', InvestmentType.STOCK, 25, 357.94, 394.80, 'Automobile'),
    ('TMPV', 'Tata Motors - PV', InvestmentType.STOCK, 25, 405.44, 296.25, 'Automobile'),
    ('WIPRO', 'Wipro Ltd', InvestmentType.STOCK, 20, 207.64, 187.64, 'IT'),
]

with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        print('❌ Admin user not found!')
        sys.exit(1)

    added = 0
    skipped = 0
    for symbol, name, inv_type, qty, avg_cost, ltp, sector in stocks:
        # Check if already exists
        existing = Investment.query.filter_by(user_id=admin.id, symbol=symbol).first()
        if existing:
            print(f'  ⏭ {symbol} already exists, skipping')
            skipped += 1
            continue

        # For ETF/MF types, use units + nav instead of quantity + buy_price
        if inv_type == InvestmentType.MUTUAL_FUND:
            inv = Investment(
                user_id=admin.id,
                investment_type=inv_type,
                name=name,
                symbol=symbol,
                units=qty,
                nav=avg_cost,
                current_price=ltp,
                buy_date=date.today(),
                sector=sector,
                broker_name='Zerodha',
            )
        else:
            inv = Investment(
                user_id=admin.id,
                investment_type=inv_type,
                name=name,
                symbol=symbol,
                quantity=qty,
                buy_price=avg_cost,
                current_price=ltp,
                buy_date=date.today(),
                sector=sector,
                broker_name='Zerodha',
            )

        db.session.add(inv)
        added += 1
        print(f'  ✅ {symbol} - {name} (Qty: {qty}, Avg: ₹{avg_cost}, LTP: ₹{ltp})')

    db.session.commit()
    print(f'\n✅ Done! Added {added} investments, skipped {skipped}.')
