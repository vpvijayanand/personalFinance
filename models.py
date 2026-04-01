from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


# ── Enums as string constants ────────────────────────────────────────────────

class IncomeType:
    SALARY = 'Salary'
    RENTAL = 'Rental Income'
    INTEREST = 'Interest Income'
    DIVIDEND = 'Dividend'
    BUSINESS = 'Business Income'
    CAPITAL_GAINS = 'Capital Gains'
    OTHER = 'Other'
    ALL = [SALARY, RENTAL, INTEREST, DIVIDEND, BUSINESS, CAPITAL_GAINS, OTHER]


class Frequency:
    ONE_TIME = 'One-time'
    WEEKLY = 'Weekly'
    BIMONTHLY = 'Bi-monthly'
    MONTHLY = 'Monthly'
    QUARTERLY = 'Quarterly'
    HALF_YEARLY = 'Half-yearly'
    YEARLY = 'Yearly'
    ALL = [ONE_TIME, WEEKLY, BIMONTHLY, MONTHLY, QUARTERLY, HALF_YEARLY, YEARLY]


class PaymentMethod:
    CASH = 'Cash'
    UPI = 'UPI'
    CREDIT_CARD = 'Credit Card'
    DEBIT_CARD = 'Debit Card'
    NETBANKING = 'Netbanking'
    WALLET = 'Wallet'
    ALL = [CASH, UPI, CREDIT_CARD, DEBIT_CARD, NETBANKING, WALLET]


class AccountType:
    SAVINGS = 'Savings'
    CURRENT = 'Current'
    CREDIT_CARD = 'Credit Card'
    WALLET = 'Wallet'
    ALL = [SAVINGS, CURRENT, CREDIT_CARD, WALLET]


class TransferType:
    SELF = 'Self'
    EXTERNAL = 'External'
    ALL = [SELF, EXTERNAL]


class InvestmentType:
    STOCK = 'Stock'
    MUTUAL_FUND = 'Mutual Fund'
    BOND = 'Bond'
    FD = 'Fixed Deposit'
    RD = 'Recurring Deposit'
    GOLD = 'Gold'
    CHIT_FUND = 'Private Chit'
    REAL_ESTATE = 'Real Estate'
    OTHER = 'Other'
    ALL = [STOCK, MUTUAL_FUND, BOND, FD, RD, GOLD, CHIT_FUND, REAL_ESTATE, OTHER]


class InsuranceType:
    HEALTH = 'Health'
    VEHICLE = 'Vehicle'
    TERM = 'Term Life'
    WHOLE_LIFE = 'Whole Life'
    HOME = 'Home'
    TRAVEL = 'Travel'
    OTHER = 'Other'
    ALL = [HEALTH, VEHICLE, TERM, WHOLE_LIFE, HOME, TRAVEL, OTHER]


class LoanType:
    HOME = 'Home Loan'
    PERSONAL = 'Personal Loan'
    CAR = 'Car Loan'
    EDUCATION = 'Education Loan'
    GOLD = 'Gold Loan'
    OTHER = 'Other'
    ALL = [HOME, PERSONAL, CAR, EDUCATION, GOLD, OTHER]


class RecurringStatus:
    ACTIVE = 'Active'
    PAUSED = 'Paused'
    COMPLETED = 'Completed'
    ALL = [ACTIVE, PAUSED, COMPLETED]


class TransactionStatus:
    COMPLETED = 'Completed'
    PENDING = 'Pending'
    OVERDUE = 'Overdue'
    CANCELLED = 'Cancelled'
    ALL = [COMPLETED, PENDING, OVERDUE, CANCELLED]


# ── Models ───────────────────────────────────────────────────────────────────

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(150), default='')
    is_admin = db.Column(db.Boolean, default=False)
    is_active_user = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    accounts = db.relationship('Account', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    incomes = db.relationship('Income', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    expenses = db.relationship('Expense', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    investments = db.relationship('Investment', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    insurances = db.relationship('Insurance', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    liabilities = db.relationship('Liability', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    transfers = db.relationship('Transfer', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    recurring_transactions = db.relationship('RecurringTransaction', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    budgets = db.relationship('Budget', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class ExpenseCategory(db.Model):
    __tablename__ = 'expense_categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    icon = db.Column(db.String(50), default='bi-tag')
    color = db.Column(db.String(20), default='#6c757d')
    is_active = db.Column(db.Boolean, default=True)

    subcategories = db.relationship('ExpenseSubcategory', backref='category', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<ExpenseCategory {self.name}>'


class ExpenseSubcategory(db.Model):
    __tablename__ = 'expense_subcategories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('expense_categories.id'), nullable=False)
    is_active = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f'<ExpenseSubcategory {self.name}>'


class IncomeCategory(db.Model):
    __tablename__ = 'income_categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    icon = db.Column(db.String(50), default='bi-cash')
    is_active = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f'<IncomeCategory {self.name}>'


class Account(db.Model):
    __tablename__ = 'accounts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    bank_name = db.Column(db.String(150), nullable=False)
    account_number = db.Column(db.String(50), nullable=False)
    account_number_masked = db.Column(db.String(50))
    ifsc_code = db.Column(db.String(20))
    account_type = db.Column(db.String(30), nullable=False)
    current_balance = db.Column(db.Float, default=0.0)
    credit_limit = db.Column(db.Float, default=0.0)
    billing_cycle_day = db.Column(db.Integer)  # Day of month for credit card billing
    is_active = db.Column(db.Boolean, default=True)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def mask_account_number(self):
        if self.account_number and len(self.account_number) > 4:
            self.account_number_masked = 'X' * (len(self.account_number) - 4) + self.account_number[-4:]
        else:
            self.account_number_masked = self.account_number

    def __repr__(self):
        return f'<Account {self.bank_name} - {self.account_number_masked}>'


class Income(db.Model):
    __tablename__ = 'income'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    income_type = db.Column(db.String(50), nullable=False)
    source_name = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False, index=True)
    frequency = db.Column(db.String(30), default=Frequency.ONE_TIME)
    is_taxable = db.Column(db.Boolean, default=True)
    account_id = db.Column(db.Integer, db.ForeignKey('accounts.id'))
    notes = db.Column(db.Text)
    metadata_json = db.Column(db.JSON, default={})
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    account = db.relationship('Account', backref='incomes')

    def __repr__(self):
        return f'<Income {self.income_type} - {self.amount}>'


class Expense(db.Model):
    __tablename__ = 'expenses'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey('expense_categories.id'))
    subcategory_id = db.Column(db.Integer, db.ForeignKey('expense_subcategories.id'))
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False, index=True)
    description = db.Column(db.String(300))
    payment_method = db.Column(db.String(30), default=PaymentMethod.CASH)
    account_id = db.Column(db.Integer, db.ForeignKey('accounts.id'))
    vendor_name = db.Column(db.String(200))
    location = db.Column(db.String(200))
    is_recurring = db.Column(db.Boolean, default=False)
    bill_attachment = db.Column(db.String(300))
    notes = db.Column(db.Text)
    metadata_json = db.Column(db.JSON, default={})
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    category = db.relationship('ExpenseCategory', backref='expenses')
    subcategory = db.relationship('ExpenseSubcategory', backref='expenses')
    account = db.relationship('Account', backref='expenses')

    def __repr__(self):
        return f'<Expense {self.description} - {self.amount}>'


class Transfer(db.Model):
    __tablename__ = 'transfers'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    from_account_id = db.Column(db.Integer, db.ForeignKey('accounts.id'), nullable=False)
    to_account_id = db.Column(db.Integer, db.ForeignKey('accounts.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    transfer_type = db.Column(db.String(20), default=TransferType.SELF)
    charges = db.Column(db.Float, default=0.0)
    date = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    from_account = db.relationship('Account', foreign_keys=[from_account_id], backref='transfers_out')
    to_account = db.relationship('Account', foreign_keys=[to_account_id], backref='transfers_in')

    def __repr__(self):
        return f'<Transfer {self.amount} from {self.from_account_id} to {self.to_account_id}>'


class Investment(db.Model):
    __tablename__ = 'investments'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    investment_type = db.Column(db.String(30), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    symbol = db.Column(db.String(20))
    quantity = db.Column(db.Float, default=0)
    buy_price = db.Column(db.Float, default=0)
    current_price = db.Column(db.Float, default=0)
    buy_date = db.Column(db.Date)
    maturity_date = db.Column(db.Date)
    interest_rate = db.Column(db.Float, default=0)
    duration_months = db.Column(db.Integer)
    nav = db.Column(db.Float)  # For mutual funds
    units = db.Column(db.Float)  # For mutual funds
    is_sip = db.Column(db.Boolean, default=False)
    sip_amount = db.Column(db.Float)
    returns_pct = db.Column(db.Float, default=0)
    sector = db.Column(db.String(100))
    broker_name = db.Column(db.String(150))
    payout_frequency = db.Column(db.String(30))
    account_id = db.Column(db.Integer, db.ForeignKey('accounts.id'))
    notes = db.Column(db.Text)
    metadata_json = db.Column(db.JSON, default={})
    # Chit fund fields
    chit_value = db.Column(db.Float, default=0)           # Total chit value (e.g. 1,00,000)
    monthly_installment = db.Column(db.Float, default=0)  # Monthly payment amount
    total_months = db.Column(db.Integer, default=0)       # Chit duration in months
    months_paid = db.Column(db.Integer, default=0)        # Instalments paid so far
    chit_organizer = db.Column(db.String(200))             # Who runs the chit
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    account = db.relationship('Account', backref='investments')

    @property
    def invested_value(self):
        if self.investment_type == InvestmentType.STOCK:
            return (self.quantity or 0) * (self.buy_price or 0)
        elif self.investment_type == InvestmentType.MUTUAL_FUND:
            return (self.units or 0) * (self.nav or 0)
        elif self.investment_type == InvestmentType.CHIT_FUND:
            return (self.months_paid or 0) * (self.monthly_installment or 0)
        return self.buy_price or 0

    @property
    def current_value(self):
        if self.investment_type == InvestmentType.STOCK:
            return (self.quantity or 0) * (self.current_price or 0)
        elif self.investment_type == InvestmentType.MUTUAL_FUND:
            return (self.units or 0) * (self.current_price or self.nav or 0)
        elif self.investment_type == InvestmentType.CHIT_FUND:
            return self.chit_value or 0
        return self.current_price or self.buy_price or 0

    @property
    def profit_loss(self):
        return self.current_value - self.invested_value

    @property
    def profit_loss_pct(self):
        if self.invested_value > 0:
            return ((self.current_value - self.invested_value) / self.invested_value) * 100
        return 0

    def __repr__(self):
        return f'<Investment {self.name} ({self.investment_type})>'


class Insurance(db.Model):
    __tablename__ = 'insurance'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    insurance_type = db.Column(db.String(30), nullable=False)
    policy_number = db.Column(db.String(100), nullable=False)
    provider_name = db.Column(db.String(200), nullable=False)
    premium_amount = db.Column(db.Float, nullable=False)
    premium_frequency = db.Column(db.String(30), default=Frequency.YEARLY)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    coverage_amount = db.Column(db.Float, default=0)
    key_benefits = db.Column(db.Text)
    nominee_name = db.Column(db.String(200))
    nominee_relation = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    notes = db.Column(db.Text)
    metadata_json = db.Column(db.JSON, default={})
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def is_expired(self):
        return self.end_date < date.today()

    @property
    def days_to_renewal(self):
        if self.end_date:
            delta = self.end_date - date.today()
            return delta.days
        return None

    def __repr__(self):
        return f'<Insurance {self.insurance_type} - {self.policy_number}>'


class Liability(db.Model):
    __tablename__ = 'liabilities'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    liability_type = db.Column(db.String(50), nullable=False)  # PF, Gratuity, Loan
    name = db.Column(db.String(200), nullable=False)

    # Loan-specific fields
    loan_type = db.Column(db.String(30))
    lender_name = db.Column(db.String(200))
    interest_rate = db.Column(db.Float, default=0)
    tenure_months = db.Column(db.Integer)
    emi_amount = db.Column(db.Float, default=0)
    outstanding_balance = db.Column(db.Float, default=0)
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)

    # PF-specific fields
    employer_contribution = db.Column(db.Float, default=0)
    employee_contribution = db.Column(db.Float, default=0)
    total_balance = db.Column(db.Float, default=0)

    # Gratuity-specific fields
    eligibility_date = db.Column(db.Date)
    estimated_value = db.Column(db.Float, default=0)

    is_active = db.Column(db.Boolean, default=True)
    notes = db.Column(db.Text)
    metadata_json = db.Column(db.JSON, default={})
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Liability {self.liability_type} - {self.name}>'


class RecurringTransaction(db.Model):
    __tablename__ = 'recurring_transactions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    name = db.Column(db.String(200), nullable=False)
    transaction_type = db.Column(db.String(20), nullable=False)  # income / expense
    amount = db.Column(db.Float, nullable=False)
    frequency = db.Column(db.String(30), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('expense_categories.id'))
    income_type = db.Column(db.String(50))
    account_id = db.Column(db.Integer, db.ForeignKey('accounts.id'))
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date)
    next_execution_date = db.Column(db.Date, nullable=False)
    auto_post = db.Column(db.Boolean, default=True)
    status = db.Column(db.String(20), default=RecurringStatus.ACTIVE)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    category = db.relationship('ExpenseCategory', backref='recurring_transactions')
    account = db.relationship('Account', backref='recurring_transactions')

    def __repr__(self):
        return f'<RecurringTransaction {self.name} - {self.frequency}>'


class Notification(db.Model):
    __tablename__ = 'notifications'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(50), default='info')  # info, warning, danger, success
    is_read = db.Column(db.Boolean, default=False)
    link = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Notification {self.title}>'


class Budget(db.Model):
    __tablename__ = 'budgets'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey('expense_categories.id'))
    month = db.Column(db.Integer, nullable=False)  # 1-12
    year = db.Column(db.Integer, nullable=False)
    budgeted_amount = db.Column(db.Float, nullable=False, default=0)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    category = db.relationship('ExpenseCategory', backref='budgets')

    __table_args__ = (
        db.UniqueConstraint('user_id', 'category_id', 'month', 'year', name='uq_budget_user_cat_month_year'),
    )

    def __repr__(self):
        return f'<Budget {self.year}-{self.month} Cat:{self.category_id}>'


# Helper function for backward compatibility
def init_db_models(db_instance):
    """Return User model - kept for backward compatibility"""
    return User
