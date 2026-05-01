"""One-time script to seed term life insurance policy."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models import db, Insurance, InsuranceType, User, Frequency
from datetime import date
from dateutil.relativedelta import relativedelta

app = create_app()

with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        print('❌ Admin user not found!')
        sys.exit(1)

    policy_number = '0568030126'
    existing = Insurance.query.filter_by(user_id=admin.id, policy_number=policy_number).first()
    if existing:
        print(f'  ⏭ Policy {policy_number} already exists, skipping')
    else:
        # Policy term is 20 years; approximate start from recent premium cycle
        start = date(2026, 3, 5) - relativedelta(months=1)  # approx start based on monthly premium
        # More accurate: policy likely started around 2024-2025 given application number
        start = date(2024, 4, 5)  # estimated start
        end = start + relativedelta(years=20)

        ins = Insurance(
            user_id=admin.id,
            insurance_type=InsuranceType.TERM,
            policy_number=policy_number,
            provider_name='Acko Life Insurance (eTouch)',
            premium_amount=2296.00,
            premium_frequency=Frequency.MONTHLY,
            start_date=start,
            end_date=end,
            coverage_amount=10000000,  # ₹1 Crore
            key_benefits=(
                'Plan: eTouch Life Shield\n'
                'Cover Amount: ₹1,00,00,000 (1 Crore)\n'
                'Policy Term: 20 years\n'
                'Application No: 6138940613\n'
                'Policy No: 0568030126\n'
                'Autopay: UPI (ICICI)'
            ),
            nominee_name='Reena Bai',
            nominee_relation='Spouse',
            notes=(
                'Insured: Vijayanand Premnath\n'
                'Premium: ₹2,296/month (autopay via UPI)\n'
                'Next Due: 05 Apr 2026\n'
                'Status: Active (In Force)\n'
                'Provider: Acko Life Insurance'
            ),
        )
        db.session.add(ins)
        db.session.commit()
        print(f'  ✅ Acko eTouch Life Shield - Policy {policy_number}')
        print(f'     Cover: ₹1,00,00,000 | Premium: ₹2,296/month | Term: 20 years')
        print(f'     Nominee: Reena Bai | Insured: Vijayanand Premnath')

    print('\n✅ Done!')
