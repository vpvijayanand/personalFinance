from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime
from models import db, Insurance, InsuranceType, Frequency
from utils import safe_float

insurance_bp = Blueprint('insurance', __name__, url_prefix='/insurance')


@insurance_bp.route('/')
@login_required
def index():
    """List all insurance policies."""
    type_filter = request.args.get('type', '')
    query = Insurance.query.filter_by(user_id=current_user.id)
    if type_filter:
        query = query.filter(Insurance.insurance_type == type_filter)

    policies = query.order_by(Insurance.end_date).all()
    return render_template('insurance/index.html',
                           policies=policies,
                           insurance_types=InsuranceType.ALL,
                           current_type=type_filter)


@insurance_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Add a new insurance policy."""
    if request.method == 'POST':
        policy = Insurance(
            user_id=current_user.id,
            insurance_type=request.form.get('insurance_type'),
            policy_number=request.form.get('policy_number'),
            provider_name=request.form.get('provider_name'),
            premium_amount=safe_float(request.form.get('premium_amount')),
            premium_frequency=request.form.get('premium_frequency', Frequency.YEARLY),
            start_date=datetime.strptime(request.form.get('start_date'), '%Y-%m-%d').date(),
            end_date=datetime.strptime(request.form.get('end_date'), '%Y-%m-%d').date(),
            coverage_amount=safe_float(request.form.get('coverage_amount')),
            key_benefits=request.form.get('key_benefits', ''),
            nominee_name=request.form.get('nominee_name', ''),
            nominee_relation=request.form.get('nominee_relation', ''),
            notes=request.form.get('notes', ''),
        )
        db.session.add(policy)
        db.session.commit()
        flash(f'Insurance policy added successfully', 'success')
        return redirect(url_for('insurance.index'))

    return render_template('insurance/create.html',
                           insurance_types=InsuranceType.ALL,
                           frequencies=Frequency.ALL)


@insurance_bp.route('/<int:policy_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(policy_id):
    """Edit an insurance policy."""
    policy = Insurance.query.filter_by(id=policy_id, user_id=current_user.id).first_or_404()

    if request.method == 'POST':
        policy.insurance_type = request.form.get('insurance_type')
        policy.policy_number = request.form.get('policy_number')
        policy.provider_name = request.form.get('provider_name')
        policy.premium_amount = safe_float(request.form.get('premium_amount'))
        policy.premium_frequency = request.form.get('premium_frequency', Frequency.YEARLY)
        policy.start_date = datetime.strptime(request.form.get('start_date'), '%Y-%m-%d').date()
        policy.end_date = datetime.strptime(request.form.get('end_date'), '%Y-%m-%d').date()
        policy.coverage_amount = safe_float(request.form.get('coverage_amount'))
        policy.key_benefits = request.form.get('key_benefits', '')
        policy.nominee_name = request.form.get('nominee_name', '')
        policy.nominee_relation = request.form.get('nominee_relation', '')
        policy.notes = request.form.get('notes', '')
        db.session.commit()
        flash('Insurance policy updated successfully', 'success')
        return redirect(url_for('insurance.index'))

    return render_template('insurance/edit.html',
                           policy=policy,
                           insurance_types=InsuranceType.ALL,
                           frequencies=Frequency.ALL)


@insurance_bp.route('/<int:policy_id>/delete', methods=['POST'])
@login_required
def delete(policy_id):
    """Delete an insurance policy."""
    policy = Insurance.query.filter_by(id=policy_id, user_id=current_user.id).first_or_404()
    db.session.delete(policy)
    db.session.commit()
    flash('Insurance policy deleted', 'success')
    return redirect(url_for('insurance.index'))
