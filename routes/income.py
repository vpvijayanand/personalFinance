from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime
from models import db, Income, Account, IncomeCategory, IncomeType, Frequency
from utils import safe_float, safe_int, format_inr

income_bp = Blueprint('income', __name__, url_prefix='/income')


@income_bp.route('/')
@login_required
def index():
    """List all income entries."""
    page = request.args.get('page', 1, type=int)
    income_type_filter = request.args.get('type', '')
    month_filter = request.args.get('month', '')

    query = Income.query.filter_by(user_id=current_user.id)

    if income_type_filter:
        query = query.filter(Income.income_type == income_type_filter)
    if month_filter:
        try:
            y, m = month_filter.split('-')
            from sqlalchemy import extract
            query = query.filter(
                extract('year', Income.date) == int(y),
                extract('month', Income.date) == int(m),
            )
        except ValueError:
            pass

    incomes = query.order_by(Income.date.desc()).paginate(page=page, per_page=20, error_out=False)
    categories = IncomeCategory.query.filter_by(is_active=True).all()

    return render_template('income/index.html',
                           incomes=incomes,
                           income_types=IncomeType.ALL,
                           categories=categories,
                           current_type=income_type_filter,
                           current_month=month_filter)


@income_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Add a new income entry."""
    if request.method == 'POST':
        income = Income(
            user_id=current_user.id,
            income_type=request.form.get('income_type'),
            source_name=request.form.get('source_name'),
            amount=safe_float(request.form.get('amount')),
            date=datetime.strptime(request.form.get('date'), '%Y-%m-%d').date(),
            frequency=request.form.get('frequency', Frequency.ONE_TIME),
            is_taxable=request.form.get('is_taxable') == 'on',
            account_id=safe_int(request.form.get('account_id')) or None,
            notes=request.form.get('notes', ''),
        )
        db.session.add(income)
        db.session.commit()
        flash(f'Income of ₹{format_inr(income.amount)} added successfully', 'success')
        return redirect(url_for('income.index'))

    accounts = Account.query.filter_by(user_id=current_user.id, is_active=True).all()
    return render_template('income/create.html',
                           income_types=IncomeType.ALL,
                           frequencies=Frequency.ALL,
                           accounts=accounts)


@income_bp.route('/<int:income_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(income_id):
    """Edit an income entry."""
    income = Income.query.filter_by(id=income_id, user_id=current_user.id).first_or_404()

    if request.method == 'POST':
        income.income_type = request.form.get('income_type')
        income.source_name = request.form.get('source_name')
        income.amount = safe_float(request.form.get('amount'))
        income.date = datetime.strptime(request.form.get('date'), '%Y-%m-%d').date()
        income.frequency = request.form.get('frequency', Frequency.ONE_TIME)
        income.is_taxable = request.form.get('is_taxable') == 'on'
        income.account_id = safe_int(request.form.get('account_id')) or None
        income.notes = request.form.get('notes', '')
        db.session.commit()
        flash('Income updated successfully', 'success')
        return redirect(url_for('income.index'))

    accounts = Account.query.filter_by(user_id=current_user.id, is_active=True).all()
    return render_template('income/edit.html',
                           income=income,
                           income_types=IncomeType.ALL,
                           frequencies=Frequency.ALL,
                           accounts=accounts)


@income_bp.route('/<int:income_id>/delete', methods=['POST'])
@login_required
def delete(income_id):
    """Delete an income entry."""
    income = Income.query.filter_by(id=income_id, user_id=current_user.id).first_or_404()
    db.session.delete(income)
    db.session.commit()
    flash('Income entry deleted', 'success')
    return redirect(url_for('income.index'))
