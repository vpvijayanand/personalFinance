"""Database seed data for the Personal Finance Manager."""

from models import (
    db, User, ExpenseCategory, ExpenseSubcategory, IncomeCategory
)


def seed_all():
    """Run all seed functions."""
    seed_admin_user()
    seed_expense_categories()
    seed_income_categories()


def seed_admin_user():
    """Seed the database with an admin user if it doesn't exist."""
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@example.com',
            full_name='Administrator',
            is_admin=True,
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("✓ Admin user created (admin / admin123)")
    else:
        print("✓ Admin user already exists")


def seed_expense_categories():
    """Seed expense categories and subcategories."""
    if ExpenseCategory.query.first():
        print("✓ Expense categories already seeded")
        return

    categories = {
        'Petrol / Fuel': {
            'icon': 'bi-fuel-pump',
            'color': '#e74c3c',
            'subs': ['Petrol', 'Diesel', 'CNG', 'EV Charging'],
        },
        'Electricity (EB)': {
            'icon': 'bi-lightning',
            'color': '#f39c12',
            'subs': ['Home EB', 'Office EB'],
        },
        'Groceries': {
            'icon': 'bi-cart',
            'color': '#27ae60',
            'subs': ['Staples', 'Snacks', 'Beverages', 'Household Items'],
        },
        'Vegetables & Fruits': {
            'icon': 'bi-basket',
            'color': '#2ecc71',
            'subs': ['Vegetables', 'Fruits'],
        },
        'Food & Dining': {
            'icon': 'bi-cup-straw',
            'color': '#e67e22',
            'subs': ['Restaurant', 'Takeaway', 'Coffee', 'Street Food'],
        },
        'Hotel / Accommodation': {
            'icon': 'bi-building',
            'color': '#9b59b6',
            'subs': ['Hotel Stay', 'Airbnb', 'Resort'],
        },
        'Travel': {
            'icon': 'bi-airplane',
            'color': '#3498db',
            'subs': ['Flight', 'Train', 'Bus', 'Cab / Taxi', 'Auto'],
        },
        'EMI': {
            'icon': 'bi-credit-card-2-back',
            'color': '#e74c3c',
            'subs': ['Home Loan EMI', 'Car Loan EMI', 'Personal Loan EMI', 'Education Loan EMI'],
        },
        'Insurance Premium': {
            'icon': 'bi-shield-check',
            'color': '#1abc9c',
            'subs': ['Health Insurance', 'Vehicle Insurance', 'Term Insurance', 'Home Insurance'],
        },
        'Rent': {
            'icon': 'bi-house',
            'color': '#8e44ad',
            'subs': ['House Rent', 'Office Rent', 'Parking'],
        },
        'Shopping': {
            'icon': 'bi-bag',
            'color': '#e91e63',
            'subs': ['Clothing', 'Electronics', 'Home Decor', 'Gadgets'],
        },
        'Health & Medical': {
            'icon': 'bi-heart-pulse',
            'color': '#e74c3c',
            'subs': ['Doctor Visit', 'Medicine', 'Lab Tests', 'Hospital'],
        },
        'Education': {
            'icon': 'bi-mortarboard',
            'color': '#3f51b5',
            'subs': ['School Fees', 'Courses', 'Books', 'Coaching'],
        },
        'Entertainment': {
            'icon': 'bi-film',
            'color': '#ff9800',
            'subs': ['Movies', 'OTT Subscriptions', 'Games', 'Events'],
        },
        'Utilities': {
            'icon': 'bi-tools',
            'color': '#607d8b',
            'subs': ['Water Bill', 'Gas Bill', 'Internet', 'Phone Bill', 'DTH'],
        },
        'Personal Care': {
            'icon': 'bi-person-badge',
            'color': '#ff4081',
            'subs': ['Salon', 'Skincare', 'Gym / Fitness'],
        },
        'Gifts & Donations': {
            'icon': 'bi-gift',
            'color': '#9c27b0',
            'subs': ['Gift', 'Donation', 'Charity'],
        },
        'Taxes': {
            'icon': 'bi-receipt',
            'color': '#795548',
            'subs': ['Income Tax', 'Property Tax', 'GST', 'Other Tax'],
        },
        'Miscellaneous': {
            'icon': 'bi-three-dots',
            'color': '#6c757d',
            'subs': ['Other', 'Uncategorized'],
        },
    }

    for cat_name, cat_data in categories.items():
        cat = ExpenseCategory(
            name=cat_name,
            icon=cat_data['icon'],
            color=cat_data['color'],
        )
        db.session.add(cat)
        db.session.flush()  # Get id

        for sub_name in cat_data['subs']:
            sub = ExpenseSubcategory(name=sub_name, category_id=cat.id)
            db.session.add(sub)

    db.session.commit()
    print("✓ Expense categories seeded")


def seed_income_categories():
    """Seed income categories."""
    if IncomeCategory.query.first():
        print("✓ Income categories already seeded")
        return

    categories = [
        ('Salary', 'bi-briefcase'),
        ('Rental Income', 'bi-house-door'),
        ('Interest Income', 'bi-percent'),
        ('Dividend', 'bi-graph-up-arrow'),
        ('Business Income', 'bi-shop'),
        ('Capital Gains', 'bi-bar-chart-line'),
        ('Freelance', 'bi-laptop'),
        ('Other Income', 'bi-cash-stack'),
    ]

    for name, icon in categories:
        cat = IncomeCategory(name=name, icon=icon)
        db.session.add(cat)

    db.session.commit()
    print("✓ Income categories seeded")
