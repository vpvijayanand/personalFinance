from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Account, AccountType
from utils import safe_int, safe_float

accounts_bp = Blueprint('accounts', __name__, url_prefix='/accounts')


@accounts_bp.route('/')
@login_required
def index():
    """List all accounts."""
    accounts = Account.query.filter_by(user_id=current_user.id).order_by(Account.bank_name).all()
    total_balance = sum(a.current_balance for a in accounts if a.account_type != 'Credit Card')
    return render_template('accounts/index.html',
                           accounts=accounts,
                           total_balance=total_balance,
                           account_types=AccountType.ALL)


@accounts_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Create a new account."""
    if request.method == 'POST':
        account = Account(
            user_id=current_user.id,
            bank_name=request.form.get('bank_name'),
            account_number=request.form.get('account_number'),
            ifsc_code=request.form.get('ifsc_code', ''),
            account_type=request.form.get('account_type'),
            current_balance=safe_float(request.form.get('current_balance')),
            credit_limit=safe_float(request.form.get('credit_limit')),
            billing_cycle_day=safe_int(request.form.get('billing_cycle_day')) or None,
            notes=request.form.get('notes', ''),
        )
        account.mask_account_number()
        db.session.add(account)
        db.session.commit()
        flash(f'Account at {account.bank_name} added successfully', 'success')
        return redirect(url_for('accounts.index'))

    return render_template('accounts/create.html', account_types=AccountType.ALL)


@accounts_bp.route('/<int:account_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(account_id):
    """Edit an account."""
    account = Account.query.filter_by(id=account_id, user_id=current_user.id).first_or_404()

    if request.method == 'POST':
        account.bank_name = request.form.get('bank_name')
        account.account_number = request.form.get('account_number')
        account.ifsc_code = request.form.get('ifsc_code', '')
        account.account_type = request.form.get('account_type')
        account.current_balance = safe_float(request.form.get('current_balance'))
        account.credit_limit = safe_float(request.form.get('credit_limit'))
        account.billing_cycle_day = safe_int(request.form.get('billing_cycle_day')) or None
        account.notes = request.form.get('notes', '')
        account.mask_account_number()
        db.session.commit()
        flash('Account updated successfully', 'success')
        return redirect(url_for('accounts.index'))

    return render_template('accounts/edit.html', account=account, account_types=AccountType.ALL)


@accounts_bp.route('/<int:account_id>/delete', methods=['POST'])
@login_required
def delete(account_id):
    """Delete an account."""
    account = Account.query.filter_by(id=account_id, user_id=current_user.id).first_or_404()
    db.session.delete(account)
    db.session.commit()
    flash('Account deleted successfully', 'success')
    return redirect(url_for('accounts.index'))
