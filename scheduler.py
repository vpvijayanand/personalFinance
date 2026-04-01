"""Background scheduler for recurring transactions and notifications."""

from apscheduler.schedulers.background import BackgroundScheduler
from datetime import date, timedelta
from utils import format_inr


scheduler = BackgroundScheduler()


def process_recurring_transactions(app):
    """Process all due recurring transactions."""
    with app.app_context():
        from models import (
            db, RecurringTransaction, Income, Expense,
            Notification, RecurringStatus
        )
        from routes.recurring import calculate_next_date

        today = date.today()
        due_items = RecurringTransaction.query.filter(
            RecurringTransaction.status == RecurringStatus.ACTIVE,
            RecurringTransaction.auto_post == True,
            RecurringTransaction.next_execution_date <= today,
        ).all()

        for rec in due_items:
            try:
                if rec.transaction_type == 'income':
                    entry = Income(
                        user_id=rec.user_id,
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
                        user_id=rec.user_id,
                        category_id=rec.category_id,
                        amount=rec.amount,
                        date=today,
                        description=rec.name,
                        account_id=rec.account_id,
                        notes=f'Auto-generated from recurring: {rec.name}',
                    )
                    db.session.add(entry)

                # Create notification
                notif = Notification(
                    user_id=rec.user_id,
                    title=f'Recurring: {rec.name}',
                    message=f'₹{format_inr(rec.amount)} {rec.transaction_type} auto-posted.',
                    notification_type='success',
                    link=f'/{"income" if rec.transaction_type == "income" else "expenses"}/',
                )
                db.session.add(notif)

                # Update next execution
                rec.next_execution_date = calculate_next_date(today, rec.frequency)
                if rec.end_date and rec.next_execution_date > rec.end_date:
                    rec.status = RecurringStatus.COMPLETED

            except Exception as e:
                print(f"Error processing recurring {rec.id}: {e}")
                continue

        db.session.commit()
        if due_items:
            print(f"✓ Processed {len(due_items)} recurring transactions")


def generate_alerts(app):
    """Generate alert notifications for upcoming bills, renewals, etc."""
    with app.app_context():
        from models import db, Insurance, Notification, Liability, Account

        today = date.today()
        next_week = today + timedelta(days=7)
        next_month = today + timedelta(days=30)

        # Insurance renewal alerts
        expiring = Insurance.query.filter(
            Insurance.is_active == True,
            Insurance.end_date >= today,
            Insurance.end_date <= next_month,
        ).all()

        for ins in expiring:
            existing = Notification.query.filter(
                Notification.user_id == ins.user_id,
                Notification.title.like(f'%{ins.policy_number}%'),
                Notification.created_at >= today,
            ).first()

            if not existing:
                days = (ins.end_date - today).days
                notif = Notification(
                    user_id=ins.user_id,
                    title=f'Insurance Renewal: {ins.policy_number}',
                    message=f'{ins.insurance_type} insurance from {ins.provider_name} expires in {days} days.',
                    notification_type='warning',
                    link='/insurance/',
                )
                db.session.add(notif)

        # Low balance alerts
        low_balance_accounts = Account.query.filter(
            Account.is_active == True,
            Account.account_type.in_(['Savings', 'Current']),
            Account.current_balance < 5000,
        ).all()

        for acc in low_balance_accounts:
            existing = Notification.query.filter(
                Notification.user_id == acc.user_id,
                Notification.title.like(f'%{acc.bank_name}%Low Balance%'),
                Notification.created_at >= today,
            ).first()

            if not existing:
                notif = Notification(
                    user_id=acc.user_id,
                    title=f'Low Balance: {acc.bank_name}',
                    message=f'Your {acc.account_type} account at {acc.bank_name} has a balance of ₹{format_inr(acc.current_balance)}.',
                    notification_type='danger',
                    link='/accounts/',
                )
                db.session.add(notif)

        db.session.commit()


def init_scheduler(app):
    """Initialize the background scheduler."""
    if not scheduler.running:
        # Process recurring transactions daily at 6 AM
        scheduler.add_job(
            func=process_recurring_transactions,
            trigger='cron',
            hour=6,
            minute=0,
            args=[app],
            id='process_recurring',
            replace_existing=True,
        )

        # Generate alerts daily at 7 AM
        scheduler.add_job(
            func=generate_alerts,
            trigger='cron',
            hour=7,
            minute=0,
            args=[app],
            id='generate_alerts',
            replace_existing=True,
        )

        scheduler.start()
        print("✓ Background scheduler started")
