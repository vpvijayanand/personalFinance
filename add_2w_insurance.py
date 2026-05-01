"""One-time script to seed two-wheeler insurance policies."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models import db, Insurance, InsuranceType, User, Frequency
from datetime import date

app = create_app()

policies = [
    {
        'policy_number': 'TN47AK3136-2W',
        'provider_name': 'Two Wheeler Insurance',
        'premium_amount': 0,
        'premium_frequency': Frequency.YEARLY,
        'start_date': date(2026, 1, 5),
        'end_date': date(2027, 1, 4),
        'coverage_amount': 18078,
        'key_benefits': (
            'Vehicle: Hero Motocorp Maestro Edge\n'
            'Reg. No: TN47AK3136\n'
            'Fuel: Petrol\n'
            'Registration Year: 2018\n'
            'IDV: ₹18,078\n'
            'Engine No: JF33ABH4L10232\n'
            'Chassis No: MBLJFW018H4L10254'
        ),
        'nominee_name': '',
        'nominee_relation': '',
        'notes': (
            'Policy Holder: Vijayanand Premnath\n'
            'Make/Model: Hero Motocorp Maestro Edge\n'
            'Registration: TN47AK3136\n'
            'Email: vpvijayanand@gmail.com\n'
            'Mobile: 9894497791'
        ),
    },
    {
        'policy_number': 'TN47AE0672-2W',
        'provider_name': 'Two Wheeler Insurance',
        'premium_amount': 0,
        'premium_frequency': Frequency.YEARLY,
        'start_date': date(2025, 12, 30),
        'end_date': date(2026, 12, 29),
        'coverage_amount': 10719,
        'key_benefits': (
            'Vehicle: Honda CB Shine\n'
            'Reg. No: TN47AE0672\n'
            'Fuel: Petrol\n'
            'Registration Year: 2013\n'
            'IDV: ₹10,719\n'
            'Engine No: JC36E77766901\n'
            'Chassis No: ME4JC36JFD7507283'
        ),
        'nominee_name': '',
        'nominee_relation': '',
        'notes': (
            'Policy Holder: Vijayanand Premnath\n'
            'Make/Model: Honda CB Shine\n'
            'Registration: TN47AE0672\n'
            'Email: vpvijayanand@gmail.com\n'
            'Mobile: 9894497791'
        ),
    },
]

with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        print('❌ Admin user not found!')
        sys.exit(1)

    added = 0
    skipped = 0
    for p in policies:
        existing = Insurance.query.filter_by(user_id=admin.id, policy_number=p['policy_number']).first()
        if existing:
            print(f"  ⏭ Policy {p['policy_number']} already exists, skipping")
            skipped += 1
            continue

        ins = Insurance(user_id=admin.id, insurance_type=InsuranceType.VEHICLE, **p)
        db.session.add(ins)
        added += 1
        print(f"  ✅ {p['policy_number']} - IDV: ₹{p['coverage_amount']:,} ({p['start_date'].strftime('%d %b %Y')} → {p['end_date'].strftime('%d %b %Y')})")

    db.session.commit()
    print(f'\n✅ Done! Added {added} policies, skipped {skipped}.')
