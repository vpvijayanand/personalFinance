from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime
from models import (
    db, Expense, Account, ExpenseCategory, ExpenseSubcategory,
    PaymentMethod, Frequency
)
from utils import safe_float, safe_int, format_inr

expenses_bp = Blueprint('expenses', __name__, url_prefix='/expenses')


@expenses_bp.route('/')
@login_required
def index():
    """List all expense entries."""
    page = request.args.get('page', 1, type=int)
    cat_filter = request.args.get('category', '', type=str)
    month_filter = request.args.get('month', '')

    query = Expense.query.filter_by(user_id=current_user.id)

    if cat_filter:
        query = query.filter(Expense.category_id == int(cat_filter))
    if month_filter:
        try:
            y, m = month_filter.split('-')
            from sqlalchemy import extract
            query = query.filter(
                extract('year', Expense.date) == int(y),
                extract('month', Expense.date) == int(m),
            )
        except ValueError:
            pass

    expenses = query.order_by(Expense.date.desc()).paginate(page=page, per_page=20, error_out=False)
    categories = ExpenseCategory.query.filter_by(is_active=True).order_by(ExpenseCategory.name).all()

    return render_template('expenses/index.html',
                           expenses=expenses,
                           categories=categories,
                           current_category=cat_filter,
                           current_month=month_filter)


@expenses_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Add a new expense entry."""
    if request.method == 'POST':
        expense = Expense(
            user_id=current_user.id,
            category_id=safe_int(request.form.get('category_id')) or None,
            subcategory_id=safe_int(request.form.get('subcategory_id')) or None,
            amount=safe_float(request.form.get('amount')),
            date=datetime.strptime(request.form.get('date'), '%Y-%m-%d').date(),
            description=request.form.get('description', ''),
            payment_method=request.form.get('payment_method', PaymentMethod.CASH),
            account_id=safe_int(request.form.get('account_id')) or None,
            vendor_name=request.form.get('vendor_name', ''),
            location=request.form.get('location', ''),
            is_recurring=request.form.get('is_recurring') == 'on',
            notes=request.form.get('notes', ''),
        )

        # Handle EB bill metadata
        if request.form.get('units_consumed'):
            expense.metadata_json = {
                'units_consumed': safe_float(request.form.get('units_consumed')),
                'cost_per_unit': safe_float(request.form.get('cost_per_unit')),
                'eb_month': request.form.get('eb_month', ''),
            }

        db.session.add(expense)
        db.session.commit()
        flash(f'Expense of ₹{format_inr(expense.amount)} added successfully', 'success')
        return redirect(url_for('expenses.index'))

    categories = ExpenseCategory.query.filter_by(is_active=True).order_by(ExpenseCategory.name).all()
    accounts = Account.query.filter_by(user_id=current_user.id, is_active=True).all()
    return render_template('expenses/create.html',
                           categories=categories,
                           payment_methods=PaymentMethod.ALL,
                           accounts=accounts)


@expenses_bp.route('/subcategories/<int:category_id>')
@login_required
def get_subcategories(category_id):
    """API endpoint to get subcategories for a category."""
    subs = ExpenseSubcategory.query.filter_by(category_id=category_id, is_active=True).all()
    from flask import jsonify
    return jsonify([{'id': s.id, 'name': s.name} for s in subs])


@expenses_bp.route('/<int:expense_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(expense_id):
    """Edit an expense entry."""
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()

    if request.method == 'POST':
        expense.category_id = safe_int(request.form.get('category_id')) or None
        expense.subcategory_id = safe_int(request.form.get('subcategory_id')) or None
        expense.amount = safe_float(request.form.get('amount'))
        expense.date = datetime.strptime(request.form.get('date'), '%Y-%m-%d').date()
        expense.description = request.form.get('description', '')
        expense.payment_method = request.form.get('payment_method', PaymentMethod.CASH)
        expense.account_id = safe_int(request.form.get('account_id')) or None
        expense.vendor_name = request.form.get('vendor_name', '')
        expense.location = request.form.get('location', '')
        expense.is_recurring = request.form.get('is_recurring') == 'on'
        expense.notes = request.form.get('notes', '')

        if request.form.get('units_consumed'):
            expense.metadata_json = {
                'units_consumed': safe_float(request.form.get('units_consumed')),
                'cost_per_unit': safe_float(request.form.get('cost_per_unit')),
                'eb_month': request.form.get('eb_month', ''),
            }

        db.session.commit()
        flash('Expense updated successfully', 'success')
        return redirect(url_for('expenses.index'))

    categories = ExpenseCategory.query.filter_by(is_active=True).order_by(ExpenseCategory.name).all()
    subcategories = []
    if expense.category_id:
        subcategories = ExpenseSubcategory.query.filter_by(
            category_id=expense.category_id, is_active=True
        ).all()
    accounts = Account.query.filter_by(user_id=current_user.id, is_active=True).all()
    return render_template('expenses/edit.html',
                           expense=expense,
                           categories=categories,
                           subcategories=subcategories,
                           payment_methods=PaymentMethod.ALL,
                           accounts=accounts)


@expenses_bp.route('/<int:expense_id>/delete', methods=['POST'])
@login_required
def delete(expense_id):
    """Delete an expense entry."""
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    db.session.delete(expense)
    db.session.commit()
    flash('Expense deleted', 'success')
    return redirect(url_for('expenses.index'))
