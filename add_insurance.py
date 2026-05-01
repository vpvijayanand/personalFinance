"""One-time script to seed LIC insurance policies."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models import db, Insurance, InsuranceType, User, Frequency
from datetime import date

app = create_app()

policies = [
    {
        'insurance_type': InsuranceType.WHOLE_LIFE,
        'policy_number': '752298499',
        'provider_name': 'LIC of India',
        'premium_amount': 1287.00,
        'premium_frequency': Frequency.QUARTERLY,
        'start_date': date(2009, 1, 28),
        'end_date': date(2108, 1, 28),
        'coverage_amount': 100000,
        'key_benefits': (
            'Plan: Jeevan Tarang (Plan-178)\n'
            'Bonus (Guaranteed Addition): ₹80,900\n'
            'Premium Paying Term: 20 years\n'
            'Policy Term: 99 years\n'
            'Branch: LIC of India, Karur Br Office II (75R)\n'
            'Agent: 01671746 - A Subramanian'
        ),
        'nominee_name': 'V. Sharmily',
        'nominee_relation': 'Daughter',
        'notes': (
            'Life Assured: V. Sharmily D/O. Vijayanand\n'
            'Premium Due From: 28/04/2026\n'
            'NEFT Indication: N'
        ),
    },
    {
        'insurance_type': InsuranceType.WHOLE_LIFE,
        'policy_number': '754848506',
        'provider_name': 'LIC of India',
        'premium_amount': 8405.00,
        'premium_frequency': Frequency.QUARTERLY,
        'start_date': date(2008, 7, 4),
        'end_date': date(2078, 7, 4),
        'coverage_amount': 630000,
        'key_benefits': (
            'Plan: Jeevan Anand (Plan-149)\n'
            'Bonus (Guaranteed Addition): ₹5,07,150\n'
            'Premium Paying Term: 21 years\n'
            'Policy Term: 70 years\n'
            'Branch: LIC of India, Karur Br Office II (75R)\n'
            'Agent: 03587746 - V.P. Maheshbalaji'
        ),
        'nominee_name': 'P. Vijayanand',
        'nominee_relation': 'Self',
        'notes': (
            'Life Assured: P. Vijayanand\n'
            'Premium Due From: 04/04/2026\n'
            'PAN: AIXXXXXX8C\n'
            'NEFT Indication: Y'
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
        existing = Insurance.query.filter_by(
            user_id=admin.id,
            policy_number=p['policy_number']
        ).first()
        if existing:
            print(f"  ⏭ Policy {p['policy_number']} already exists, skipping")
            skipped += 1
            continue

        ins = Insurance(user_id=admin.id, **p)
        db.session.add(ins)
        added += 1
        print(f"  ✅ {p['provider_name']} - {p['policy_number']} (Sum Assured: ₹{p['coverage_amount']:,}, Premium: ₹{p['premium_amount']:,})")

    db.session.commit()
    print(f'\n✅ Done! Added {added} insurance policies, skipped {skipped}.')
