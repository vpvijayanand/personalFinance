from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime
from models import db, Liability, LoanType
from utils import safe_float, safe_int

liabilities_bp = Blueprint('liabilities', __name__, url_prefix='/liabilities')

LIABILITY_TYPES = ['Loan', 'Provident Fund', 'Gratuity']


@liabilities_bp.route('/')
@login_required
def index():
    """List all liabilities."""
    type_filter = request.args.get('type', '')
    query = Liability.query.filter_by(user_id=current_user.id)
    if type_filter:
        query = query.filter(Liability.liability_type == type_filter)

    liabilities = query.order_by(Liability.created_at.desc()).all()

    total_outstanding = sum(l.outstanding_balance for l in liabilities if l.is_active)
    total_pf = sum(l.total_balance for l in liabilities if l.liability_type == 'Provident Fund')
    total_gratuity = sum(l.estimated_value for l in liabilities if l.liability_type == 'Gratuity')

    return render_template('liabilities/index.html',
                           liabilities=liabilities,
                           liability_types=LIABILITY_TYPES,
                           loan_types=LoanType.ALL,
                           current_type=type_filter,
                           total_outstanding=total_outstanding,
                           total_pf=total_pf,
                           total_gratuity=total_gratuity)


@liabilities_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Add a new liability."""
    if request.method == 'POST':
        liability = Liability(
            user_id=current_user.id,
            liability_type=request.form.get('liability_type'),
            name=request.form.get('name'),
            loan_type=request.form.get('loan_type', ''),
            lender_name=request.form.get('lender_name', ''),
            interest_rate=safe_float(request.form.get('interest_rate')),
            tenure_months=safe_int(request.form.get('tenure_months')) or None,
            emi_amount=safe_float(request.form.get('emi_amount')),
            outstanding_balance=safe_float(request.form.get('outstanding_balance')),
            start_date=datetime.strptime(request.form.get('start_date'), '%Y-%m-%d').date() if request.form.get('start_date') else None,
            end_date=datetime.strptime(request.form.get('end_date'), '%Y-%m-%d').date() if request.form.get('end_date') else None,
            employer_contribution=safe_float(request.form.get('employer_contribution')),
            employee_contribution=safe_float(request.form.get('employee_contribution')),
            total_balance=safe_float(request.form.get('total_balance')),
            eligibility_date=datetime.strptime(request.form.get('eligibility_date'), '%Y-%m-%d').date() if request.form.get('eligibility_date') else None,
            estimated_value=safe_float(request.form.get('estimated_value')),
            notes=request.form.get('notes', ''),
        )
        db.session.add(liability)
        db.session.commit()
        flash('Liability added successfully', 'success')
        return redirect(url_for('liabilities.index'))

    return render_template('liabilities/create.html',
                           liability_types=LIABILITY_TYPES,
                           loan_types=LoanType.ALL)


@liabilities_bp.route('/<int:liability_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(liability_id):
    """Edit a liability."""
    liability = Liability.query.filter_by(id=liability_id, user_id=current_user.id).first_or_404()

    if request.method == 'POST':
        liability.liability_type = request.form.get('liability_type')
        liability.name = request.form.get('name')
        liability.loan_type = request.form.get('loan_type', '')
        liability.lender_name = request.form.get('lender_name', '')
        liability.interest_rate = safe_float(request.form.get('interest_rate'))
        liability.tenure_months = safe_int(request.form.get('tenure_months')) or None
        liability.emi_amount = safe_float(request.form.get('emi_amount'))
        liability.outstanding_balance = safe_float(request.form.get('outstanding_balance'))
        liability.start_date = datetime.strptime(request.form.get('start_date'), '%Y-%m-%d').date() if request.form.get('start_date') else None
        liability.end_date = datetime.strptime(request.form.get('end_date'), '%Y-%m-%d').date() if request.form.get('end_date') else None
        liability.employer_contribution = safe_float(request.form.get('employer_contribution'))
        liability.employee_contribution = safe_float(request.form.get('employee_contribution'))
        liability.total_balance = safe_float(request.form.get('total_balance'))
        liability.eligibility_date = datetime.strptime(request.form.get('eligibility_date'), '%Y-%m-%d').date() if request.form.get('eligibility_date') else None
        liability.estimated_value = safe_float(request.form.get('estimated_value'))
        liability.notes = request.form.get('notes', '')
        db.session.commit()
        flash('Liability updated successfully', 'success')
        return redirect(url_for('liabilities.index'))

    return render_template('liabilities/edit.html',
                           liability=liability,
                           liability_types=LIABILITY_TYPES,
                           loan_types=LoanType.ALL)


@liabilities_bp.route('/<int:liability_id>/delete', methods=['POST'])
@login_required
def delete(liability_id):
    """Delete a liability."""
    liability = Liability.query.filter_by(id=liability_id, user_id=current_user.id).first_or_404()
    db.session.delete(liability)
    db.session.commit()
    flash('Liability deleted', 'success')
    return redirect(url_for('liabilities.index'))
