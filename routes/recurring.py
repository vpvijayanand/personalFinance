from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta
from models import (
    db, RecurringTransaction, Account, ExpenseCategory,
    Frequency, RecurringStatus, IncomeType
)
from utils import safe_float, safe_int

recurring_bp = Blueprint('recurring', __name__, url_prefix='/recurring')


def calculate_next_date(current_date, frequency):
    """Calculate next execution date based on frequency."""
    if frequency == Frequency.WEEKLY:
        return current_date + timedelta(weeks=1)
    elif frequency == Frequency.BIMONTHLY:
        return current_date + timedelta(days=15)
    elif frequency == Frequency.MONTHLY:
        return current_date + relativedelta(months=1)
    elif frequency == Frequency.QUARTERLY:
        return current_date + relativedelta(months=3)
    elif frequency == Frequency.HALF_YEARLY:
        return current_date + relativedelta(months=6)
    elif frequency == Frequency.YEARLY:
        return current_date + relativedelta(years=1)
    return current_date


@recurring_bp.route('/')
@login_required
def index():
    """List all recurring transactions."""
    status_filter = request.args.get('status', '')
    query = RecurringTransaction.query.filter_by(user_id=current_user.id)
    if status_filter:
        query = query.filter(RecurringTransaction.status == status_filter)

    recurring = query.order_by(RecurringTransaction.next_execution_date).all()

    # Mark overdue
    today = date.today()
    for r in recurring:
        if r.status == RecurringStatus.ACTIVE and r.next_execution_date < today:
            r.status = 'Overdue'

    return render_template('recurring/index.html',
                           recurring=recurring,
                           statuses=RecurringStatus.ALL + ['Overdue'],
                           current_status=status_filter)


@recurring_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Create a new recurring transaction."""
    if request.method == 'POST':
        start_date = datetime.strptime(request.form.get('start_date'), '%Y-%m-%d').date()
        frequency = request.form.get('frequency')

        rec = RecurringTransaction(
            user_id=current_user.id,
            name=request.form.get('name'),
            transaction_type=request.form.get('transaction_type'),
            amount=safe_float(request.form.get('amount')),
            frequency=frequency,
            category_id=safe_int(request.form.get('category_id')) or None,
            income_type=request.form.get('income_type', ''),
            account_id=safe_int(request.form.get('account_id')) or None,
            start_date=start_date,
            end_date=datetime.strptime(request.form.get('end_date'), '%Y-%m-%d').date() if request.form.get('end_date') else None,
            next_execution_date=start_date,
            auto_post=request.form.get('auto_post') == 'on',
            notes=request.form.get('notes', ''),
        )
        db.session.add(rec)
        db.session.commit()
        flash('Recurring transaction created', 'success')
        return redirect(url_for('recurring.index'))

    categories = ExpenseCategory.query.filter_by(is_active=True).order_by(ExpenseCategory.name).all()
    accounts = Account.query.filter_by(user_id=current_user.id, is_active=True).all()
    return render_template('recurring/create.html',
                           frequencies=Frequency.ALL,
                           categories=categories,
                           income_types=IncomeType.ALL,
                           accounts=accounts)


@recurring_bp.route('/<int:rec_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(rec_id):
    """Edit a recurring transaction."""
    rec = RecurringTransaction.query.filter_by(id=rec_id, user_id=current_user.id).first_or_404()

    if request.method == 'POST':
        rec.name = request.form.get('name')
        rec.transaction_type = request.form.get('transaction_type')
        rec.amount = safe_float(request.form.get('amount'))
        rec.frequency = request.form.get('frequency')
        rec.category_id = safe_int(request.form.get('category_id')) or None
        rec.income_type = request.form.get('income_type', '')
        rec.account_id = safe_int(request.form.get('account_id')) or None
        rec.start_date = datetime.strptime(request.form.get('start_date'), '%Y-%m-%d').date()
        rec.end_date = datetime.strptime(request.form.get('end_date'), '%Y-%m-%d').date() if request.form.get('end_date') else None
        rec.auto_post = request.form.get('auto_post') == 'on'
        rec.status = request.form.get('status', RecurringStatus.ACTIVE)
        rec.notes = request.form.get('notes', '')
        db.session.commit()
        flash('Recurring transaction updated', 'success')
        return redirect(url_for('recurring.index'))

    categories = ExpenseCategory.query.filter_by(is_active=True).order_by(ExpenseCategory.name).all()
    accounts = Account.query.filter_by(user_id=current_user.id, is_active=True).all()
    return render_template('recurring/edit.html',
                           rec=rec,
                           frequencies=Frequency.ALL,
                           statuses=RecurringStatus.ALL,
                           categories=categories,
                           income_types=IncomeType.ALL,
                           accounts=accounts)


@recurring_bp.route('/<int:rec_id>/delete', methods=['POST'])
@login_required
def delete(rec_id):
    """Delete a recurring transaction."""
    rec = RecurringTransaction.query.filter_by(id=rec_id, user_id=current_user.id).first_or_404()
    db.session.delete(rec)
    db.session.commit()
    flash('Recurring transaction deleted', 'success')
    return redirect(url_for('recurring.index'))


@recurring_bp.route('/<int:rec_id>/execute', methods=['POST'])
@login_required
def execute_now(rec_id):
    """Manually execute a recurring transaction now."""
    rec = RecurringTransaction.query.filter_by(id=rec_id, user_id=current_user.id).first_or_404()

    from models import Income, Expense
    today = date.today()

    if rec.transaction_type == 'income':
        entry = Income(
            user_id=current_user.id,
            income_type=rec.income_type or 'Other',
            source_name=rec.name,
            amount=rec.amount,
            date=today,
            frequency=rec.frequency,
            account_id=rec.account_id,
            notes=f'Auto-generated from recurring: {rec.name}',
        )
        db.session.add(entry)
    else:
        entry = Expense(
            user_id=current_user.id,
            category_id=rec.category_id,
            amount=rec.amount,
            date=today,
            description=rec.name,
            account_id=rec.account_id,
            notes=f'Auto-generated from recurring: {rec.name}',
        )
        db.session.add(entry)

    # Update next execution date
    rec.next_execution_date = calculate_next_date(today, rec.frequency)

    # Check if completed
    if rec.end_date and rec.next_execution_date > rec.end_date:
        rec.status = RecurringStatus.COMPLETED

    db.session.commit()
    flash(f'Recurring transaction "{rec.name}" executed', 'success')
    return redirect(url_for('recurring.index'))
