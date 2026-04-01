from flask import Blueprint, render_template
from flask_login import login_required, current_user
from datetime import datetime, date, timedelta
from sqlalchemy import func, extract
from models import (
    db, Account, Income, Expense, Investment, Insurance,
    Liability, Notification, ExpenseCategory, Budget
)

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')


@dashboard_bp.route('/')
@login_required
def index():
    """Main dashboard with financial overview."""
    uid = current_user.id
    today = date.today()
    current_month = today.month
    current_year = today.year

    # ── Net Worth ────────────────────────────────────────────────────────
    total_bank_balance = db.session.query(
        func.coalesce(func.sum(Account.current_balance), 0)
    ).filter(Account.user_id == uid, Account.is_active == True,
             Account.account_type != 'Credit Card').scalar()

    total_investments = db.session.query(
        func.coalesce(func.sum(Investment.current_price * Investment.quantity), 0)
    ).filter(Investment.user_id == uid).scalar()

    # MF value
    from sqlalchemy import case
    mf_value = db.session.query(
        func.coalesce(func.sum(
            Investment.units * func.coalesce(Investment.current_price, Investment.nav)
        ), 0)
    ).filter(
        Investment.user_id == uid,
        Investment.investment_type == 'Mutual Fund'
    ).scalar()

    total_liabilities = db.session.query(
        func.coalesce(func.sum(Liability.outstanding_balance), 0)
    ).filter(Liability.user_id == uid, Liability.is_active == True).scalar()

    credit_card_balance = db.session.query(
        func.coalesce(func.sum(Account.current_balance), 0)
    ).filter(Account.user_id == uid, Account.account_type == 'Credit Card',
             Account.is_active == True).scalar()

    net_worth = float(total_bank_balance) + float(total_investments) + float(mf_value) - float(total_liabilities) - abs(float(credit_card_balance))

    # ── Monthly Income vs Expense ────────────────────────────────────────
    monthly_income = db.session.query(
        func.coalesce(func.sum(Income.amount), 0)
    ).filter(
        Income.user_id == uid,
        extract('month', Income.date) == current_month,
        extract('year', Income.date) == current_year,
    ).scalar()

    monthly_expense = db.session.query(
        func.coalesce(func.sum(Expense.amount), 0)
    ).filter(
        Expense.user_id == uid,
        extract('month', Expense.date) == current_month,
        extract('year', Expense.date) == current_year,
    ).scalar()

    monthly_savings = float(monthly_income) - float(monthly_expense)

    # ── Expense Breakdown by Category (current month) ────────────────────
    expense_breakdown = db.session.query(
        ExpenseCategory.name,
        ExpenseCategory.color,
        func.sum(Expense.amount).label('total')
    ).join(Expense, Expense.category_id == ExpenseCategory.id).filter(
        Expense.user_id == uid,
        extract('month', Expense.date) == current_month,
        extract('year', Expense.date) == current_year,
    ).group_by(ExpenseCategory.name, ExpenseCategory.color).order_by(
        func.sum(Expense.amount).desc()
    ).all()

    # ── 6-Month Income vs Expense Trend ──────────────────────────────────
    trend_labels = []
    trend_income = []
    trend_expense = []
    for i in range(5, -1, -1):
        d = today - timedelta(days=i * 30)
        m, y = d.month, d.year
        trend_labels.append(d.strftime('%b %Y'))

        inc = db.session.query(func.coalesce(func.sum(Income.amount), 0)).filter(
            Income.user_id == uid,
            extract('month', Income.date) == m,
            extract('year', Income.date) == y,
        ).scalar()
        exp = db.session.query(func.coalesce(func.sum(Expense.amount), 0)).filter(
            Expense.user_id == uid,
            extract('month', Expense.date) == m,
            extract('year', Expense.date) == y,
        ).scalar()
        trend_income.append(float(inc))
        trend_expense.append(float(exp))

    # ── Upcoming Payments (next 7 days) ──────────────────────────────────
    upcoming_insurances = Insurance.query.filter(
        Insurance.user_id == uid,
        Insurance.end_date <= today + timedelta(days=30),
        Insurance.end_date >= today,
        Insurance.is_active == True,
    ).all()

    # ── Recent Transactions ──────────────────────────────────────────────
    recent_incomes = Income.query.filter_by(user_id=uid).order_by(
        Income.date.desc()
    ).limit(5).all()

    recent_expenses = Expense.query.filter_by(user_id=uid).order_by(
        Expense.date.desc()
    ).limit(5).all()

    # ── Unread Notifications ─────────────────────────────────────────────
    notifications = Notification.query.filter_by(
        user_id=uid, is_read=False
    ).order_by(Notification.created_at.desc()).limit(5).all()

    # ── Accounts summary ─────────────────────────────────────────────────
    accounts = Account.query.filter_by(user_id=uid, is_active=True).all()

    return render_template('dashboard/index.html',
        net_worth=net_worth,
        total_bank_balance=float(total_bank_balance),
        total_investments=float(total_investments) + float(mf_value),
        total_liabilities=float(total_liabilities) + abs(float(credit_card_balance)),
        monthly_income=float(monthly_income),
        monthly_expense=float(monthly_expense),
        monthly_savings=monthly_savings,
        expense_breakdown=expense_breakdown,
        trend_labels=trend_labels,
        trend_income=trend_income,
        trend_expense=trend_expense,
        upcoming_insurances=upcoming_insurances,
        recent_incomes=recent_incomes,
        recent_expenses=recent_expenses,
        notifications=notifications,
        accounts=accounts,
    )
