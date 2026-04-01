from flask import Blueprint, render_template, request, Response
from flask_login import login_required, current_user
from datetime import date
from sqlalchemy import func, extract
from models import db, Income, Expense, ExpenseCategory, Investment, Account
import csv
import io

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


@reports_bp.route('/')
@login_required
def index():
    """Reports landing page."""
    return render_template('reports/index.html')


@reports_bp.route('/income-expense')
@login_required
def income_expense():
    """Monthly income vs expense report."""
    uid = current_user.id
    year = request.args.get('year', date.today().year, type=int)

    data = []
    for m in range(1, 13):
        inc = db.session.query(func.coalesce(func.sum(Income.amount), 0)).filter(
            Income.user_id == uid,
            extract('month', Income.date) == m,
            extract('year', Income.date) == year,
        ).scalar()

        exp = db.session.query(func.coalesce(func.sum(Expense.amount), 0)).filter(
            Expense.user_id == uid,
            extract('month', Expense.date) == m,
            extract('year', Expense.date) == year,
        ).scalar()

        data.append({
            'month': date(year, m, 1).strftime('%b'),
            'income': float(inc),
            'expense': float(exp),
            'savings': float(inc) - float(exp),
        })

    return render_template('reports/income_expense.html', data=data, year=year)


@reports_bp.route('/category-wise')
@login_required
def category_wise():
    """Category-wise expense breakdown."""
    uid = current_user.id
    month = request.args.get('month', date.today().month, type=int)
    year = request.args.get('year', date.today().year, type=int)

    breakdown = db.session.query(
        ExpenseCategory.name,
        ExpenseCategory.color,
        func.sum(Expense.amount).label('total')
    ).join(Expense, Expense.category_id == ExpenseCategory.id).filter(
        Expense.user_id == uid,
        extract('month', Expense.date) == month,
        extract('year', Expense.date) == year,
    ).group_by(ExpenseCategory.name, ExpenseCategory.color).order_by(
        func.sum(Expense.amount).desc()
    ).all()

    total = sum(b.total for b in breakdown) if breakdown else 0

    return render_template('reports/category_wise.html',
                           breakdown=breakdown, total=total,
                           month=month, year=year)


@reports_bp.route('/export/income')
@login_required
def export_income():
    """Export income data as CSV."""
    incomes = Income.query.filter_by(user_id=current_user.id).order_by(Income.date.desc()).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Type', 'Source', 'Amount', 'Frequency', 'Taxable', 'Notes'])
    for i in incomes:
        writer.writerow([i.date, i.income_type, i.source_name, i.amount,
                         i.frequency, 'Yes' if i.is_taxable else 'No', i.notes or ''])

    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=income_export.csv'}
    )


@reports_bp.route('/export/expenses')
@login_required
def export_expenses():
    """Export expense data as CSV."""
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Category', 'Description', 'Amount', 'Payment Method', 'Vendor', 'Notes'])
    for e in expenses:
        cat_name = e.category.name if e.category else ''
        writer.writerow([e.date, cat_name, e.description, e.amount,
                         e.payment_method, e.vendor_name or '', e.notes or ''])

    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=expenses_export.csv'}
    )
