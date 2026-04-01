from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime
from models import db, Investment, Account, InvestmentType, Frequency
from utils import safe_float, safe_int

investments_bp = Blueprint('investments', __name__, url_prefix='/investments')


@investments_bp.route('/')
@login_required
def index():
    """List all investments."""
    type_filter = request.args.get('type', '')
    query = Investment.query.filter_by(user_id=current_user.id)
    if type_filter:
        query = query.filter(Investment.investment_type == type_filter)

    investments = query.order_by(Investment.buy_date.desc()).all()

    # Summary
    total_invested = sum(i.invested_value for i in investments)
    total_current = sum(i.current_value for i in investments)
    total_pl = total_current - total_invested

    return render_template('investments/index.html',
                           investments=investments,
                           investment_types=InvestmentType.ALL,
                           current_type=type_filter,
                           total_invested=total_invested,
                           total_current=total_current,
                           total_pl=total_pl)


@investments_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Add a new investment."""
    if request.method == 'POST':
        inv = Investment(
            user_id=current_user.id,
            investment_type=request.form.get('investment_type'),
            name=request.form.get('name'),
            symbol=request.form.get('symbol', ''),
            quantity=safe_float(request.form.get('quantity')),
            buy_price=safe_float(request.form.get('buy_price')),
            current_price=safe_float(request.form.get('current_price')),
            buy_date=datetime.strptime(request.form.get('buy_date'), '%Y-%m-%d').date() if request.form.get('buy_date') else None,
            maturity_date=datetime.strptime(request.form.get('maturity_date'), '%Y-%m-%d').date() if request.form.get('maturity_date') else None,
            interest_rate=safe_float(request.form.get('interest_rate')),
            duration_months=safe_int(request.form.get('duration_months')) or None,
            nav=safe_float(request.form.get('nav')) or None,
            units=safe_float(request.form.get('units')) or None,
            is_sip=request.form.get('is_sip') == 'on',
            sip_amount=safe_float(request.form.get('sip_amount')) or None,
            sector=request.form.get('sector', ''),
            broker_name=request.form.get('broker_name', ''),
            payout_frequency=request.form.get('payout_frequency', ''),
            account_id=safe_int(request.form.get('account_id')) or None,
            notes=request.form.get('notes', ''),
            chit_value=safe_float(request.form.get('chit_value')),
            monthly_installment=safe_float(request.form.get('monthly_installment')),
            total_months=safe_int(request.form.get('total_months')),
            months_paid=safe_int(request.form.get('months_paid')),
            chit_organizer=request.form.get('chit_organizer', ''),
        )
        db.session.add(inv)
        db.session.commit()
        flash(f'Investment "{inv.name}" added successfully', 'success')
        return redirect(url_for('investments.index'))

    accounts = Account.query.filter_by(user_id=current_user.id, is_active=True).all()
    return render_template('investments/create.html',
                           investment_types=InvestmentType.ALL,
                           frequencies=Frequency.ALL,
                           accounts=accounts)


@investments_bp.route('/<int:inv_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(inv_id):
    """Edit an investment."""
    inv = Investment.query.filter_by(id=inv_id, user_id=current_user.id).first_or_404()

    if request.method == 'POST':
        inv.investment_type = request.form.get('investment_type')
        inv.name = request.form.get('name')
        inv.symbol = request.form.get('symbol', '')
        inv.quantity = safe_float(request.form.get('quantity'))
        inv.buy_price = safe_float(request.form.get('buy_price'))
        inv.current_price = safe_float(request.form.get('current_price'))
        inv.buy_date = datetime.strptime(request.form.get('buy_date'), '%Y-%m-%d').date() if request.form.get('buy_date') else None
        inv.maturity_date = datetime.strptime(request.form.get('maturity_date'), '%Y-%m-%d').date() if request.form.get('maturity_date') else None
        inv.interest_rate = safe_float(request.form.get('interest_rate'))
        inv.duration_months = safe_int(request.form.get('duration_months')) or None
        inv.nav = safe_float(request.form.get('nav')) or None
        inv.units = safe_float(request.form.get('units')) or None
        inv.is_sip = request.form.get('is_sip') == 'on'
        inv.sip_amount = safe_float(request.form.get('sip_amount')) or None
        inv.sector = request.form.get('sector', '')
        inv.broker_name = request.form.get('broker_name', '')
        inv.payout_frequency = request.form.get('payout_frequency', '')
        inv.account_id = safe_int(request.form.get('account_id')) or None
        inv.notes = request.form.get('notes', '')
        inv.chit_value = safe_float(request.form.get('chit_value'))
        inv.monthly_installment = safe_float(request.form.get('monthly_installment'))
        inv.total_months = safe_int(request.form.get('total_months'))
        inv.months_paid = safe_int(request.form.get('months_paid'))
        inv.chit_organizer = request.form.get('chit_organizer', '')
        db.session.commit()
        flash('Investment updated successfully', 'success')
        return redirect(url_for('investments.index'))

    accounts = Account.query.filter_by(user_id=current_user.id, is_active=True).all()
    return render_template('investments/edit.html',
                           investment=inv,
                           investment_types=InvestmentType.ALL,
                           frequencies=Frequency.ALL,
                           accounts=accounts)


@investments_bp.route('/<int:inv_id>/delete', methods=['POST'])
@login_required
def delete(inv_id):
    """Delete an investment."""
    inv = Investment.query.filter_by(id=inv_id, user_id=current_user.id).first_or_404()
    db.session.delete(inv)
    db.session.commit()
    flash('Investment deleted', 'success')
    return redirect(url_for('investments.index'))
