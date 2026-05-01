"""One-time script to seed vehicle insurance policy."""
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

    policy_number = 'TN11AY9942-CAR'
    existing = Insurance.query.filter_by(user_id=admin.id, policy_number=policy_number).first()
    if existing:
        print(f'  ⏭ Policy already exists, skipping')
    else:
        start = date(2025, 6, 9)
        end = start + relativedelta(years=1) - relativedelta(days=1)  # Jun 08, 2026

        ins = Insurance(
            user_id=admin.id,
            insurance_type=InsuranceType.VEHICLE,
            policy_number=policy_number,
            provider_name='Acko General Insurance',
            premium_amount=11457.00,
            premium_frequency=Frequency.YEARLY,
            start_date=start,
            end_date=end,
            coverage_amount=0,
            key_benefits=(
                'Plan: Comprehensive Car Insurance\n'
                'Vehicle: SKODA Kushaq\n'
                'Variant: Ambition 1.0L TSI MT\n'
                'Reg. No: TN11AY9942'
            ),
            nominee_name='Reenabai',
            nominee_relation='Family',
            notes=(
                'Make/Model: SKODA Kushaq\n'
                'Variant: Ambition 1.0L TSI MT\n'
                'Registration: TN11AY9942\n'
                'Comprehensive Plan via Acko'
            ),
        )
        db.session.add(ins)
        db.session.commit()
        print(f'  ✅ Acko - Car Insurance - SKODA Kushaq (TN11AY9942), Premium: ₹11,457, {start.strftime("%d %b %Y")} → {end.strftime("%d %b %Y")}')

    print('\n✅ Done!')
