from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime
from models import db, Transfer, Account, TransferType
from utils import safe_float, safe_int, format_inr

transfers_bp = Blueprint('transfers', __name__, url_prefix='/transfers')


@transfers_bp.route('/')
@login_required
def index():
    """List all transfers."""
    page = request.args.get('page', 1, type=int)
    transfers = Transfer.query.filter_by(user_id=current_user.id).order_by(
        Transfer.date.desc()
    ).paginate(page=page, per_page=20, error_out=False)

    return render_template('transfers/index.html', transfers=transfers)


@transfers_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Create a new fund transfer."""
    if request.method == 'POST':
        from_account_id = safe_int(request.form.get('from_account_id'))
        to_account_id = safe_int(request.form.get('to_account_id'))
        amount = safe_float(request.form.get('amount'))
        charges = safe_float(request.form.get('charges'))

        if from_account_id == to_account_id:
            flash('From and To accounts cannot be the same', 'danger')
            accounts = Account.query.filter_by(user_id=current_user.id, is_active=True).all()
            return render_template('transfers/create.html',
                                   accounts=accounts, transfer_types=TransferType.ALL)

        transfer = Transfer(
            user_id=current_user.id,
            from_account_id=from_account_id,
            to_account_id=to_account_id,
            amount=amount,
            transfer_type=request.form.get('transfer_type', TransferType.SELF),
            charges=charges,
            notes=request.form.get('notes', ''),
        )

        # Update account balances
        from_acc = Account.query.get(from_account_id)
        to_acc = Account.query.get(to_account_id)
        if from_acc and to_acc:
            from_acc.current_balance -= (amount + charges)
            to_acc.current_balance += amount

        db.session.add(transfer)
        db.session.commit()
        flash(f'Transfer of ₹{format_inr(amount)} completed', 'success')
        return redirect(url_for('transfers.index'))

    accounts = Account.query.filter_by(user_id=current_user.id, is_active=True).all()
    return render_template('transfers/create.html',
                           accounts=accounts, transfer_types=TransferType.ALL)


@transfers_bp.route('/<int:transfer_id>/delete', methods=['POST'])
@login_required
def delete(transfer_id):
    """Delete a transfer (reverse balances)."""
    transfer = Transfer.query.filter_by(id=transfer_id, user_id=current_user.id).first_or_404()

    # Reverse balances
    from_acc = Account.query.get(transfer.from_account_id)
    to_acc = Account.query.get(transfer.to_account_id)
    if from_acc and to_acc:
        from_acc.current_balance += (transfer.amount + transfer.charges)
        to_acc.current_balance -= transfer.amount

    db.session.delete(transfer)
    db.session.commit()
    flash('Transfer reversed and deleted', 'success')
    return redirect(url_for('transfers.index'))
