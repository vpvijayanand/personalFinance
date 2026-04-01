from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import date, timedelta
from sqlalchemy import func, extract
from models import (
    db, Budget, Income, Expense, ExpenseCategory, Frequency
)
from utils import safe_float, safe_int

planning_bp = Blueprint('planning', __name__, url_prefix='/planning')


@planning_bp.route('/')
@login_required
def index():
    """Financial planning overview with 12-month projection."""
    uid = current_user.id
    today = date.today()
    current_month = today.month
    current_year = today.year

    # Get all categories for budget
    categories = ExpenseCategory.query.filter_by(is_active=True).order_by(ExpenseCategory.name).all()

    # Build 12-month projection
    months = []
    for i in range(12):
        m = ((current_month - 1 + i) % 12) + 1
        y = current_year + ((current_month - 1 + i) // 12)

        # Actual income
        actual_income = db.session.query(
            func.coalesce(func.sum(Income.amount), 0)
        ).filter(
            Income.user_id == uid,
            extract('month', Income.date) == m,
            extract('year', Income.date) == y,
        ).scalar()

        # Actual expenses
        actual_expense = db.session.query(
            func.coalesce(func.sum(Expense.amount), 0)
        ).filter(
            Expense.user_id == uid,
            extract('month', Expense.date) == m,
            extract('year', Expense.date) == y,
        ).scalar()

        # Budget (sum of all category budgets for this month)
        budgeted = db.session.query(
            func.coalesce(func.sum(Budget.budgeted_amount), 0)
        ).filter(
            Budget.user_id == uid,
            Budget.month == m,
            Budget.year == y,
        ).scalar()

        months.append({
            'month': m,
            'year': y,
            'label': date(y, m, 1).strftime('%b %Y'),
            'actual_income': float(actual_income),
            'actual_expense': float(actual_expense),
            'budgeted': float(budgeted),
            'surplus': float(actual_income) - float(actual_expense),
            'is_past': date(y, m, 1) < today.replace(day=1),
        })

    # Category-wise budget vs actual for current month
    category_budget = []
    for cat in categories:
        budg = Budget.query.filter_by(
            user_id=uid, category_id=cat.id,
            month=current_month, year=current_year
        ).first()

        actual = db.session.query(
            func.coalesce(func.sum(Expense.amount), 0)
        ).filter(
            Expense.user_id == uid,
            Expense.category_id == cat.id,
            extract('month', Expense.date) == current_month,
            extract('year', Expense.date) == current_year,
        ).scalar()

        category_budget.append({
            'category': cat,
            'budgeted': budg.budgeted_amount if budg else 0,
            'actual': float(actual),
            'variance': (budg.budgeted_amount if budg else 0) - float(actual),
        })

    return render_template('planning/index.html',
                           months=months,
                           category_budget=category_budget,
                           categories=categories,
                           current_month=current_month,
                           current_year=current_year)


@planning_bp.route('/budget', methods=['POST'])
@login_required
def save_budget():
    """Save budget entries."""
    month = safe_int(request.form.get('month'), date.today().month)
    year = safe_int(request.form.get('year'), date.today().year)

    categories = ExpenseCategory.query.filter_by(is_active=True).all()
    for cat in categories:
        raw = request.form.get(f'budget_{cat.id}', '')
        amount = safe_float(raw)
        if not amount:
            continue

        existing = Budget.query.filter_by(
            user_id=current_user.id,
            category_id=cat.id,
            month=month,
            year=year,
        ).first()

        if existing:
            existing.budgeted_amount = amount
        else:
            budget = Budget(
                user_id=current_user.id,
                category_id=cat.id,
                month=month,
                year=year,
                budgeted_amount=amount,
            )
            db.session.add(budget)

    db.session.commit()
    flash(f'Budget for {date(year, month, 1).strftime("%B %Y")} saved', 'success')
    return redirect(url_for('planning.index'))
