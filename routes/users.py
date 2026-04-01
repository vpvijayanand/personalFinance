from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from functools import wraps
from models import db, User

users_bp = Blueprint('users', __name__, url_prefix='/users')


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('You do not have permission to access this page', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return wrapper


@users_bp.route('/')
@login_required
@admin_required
def list_users():
    """List all users (admin only)."""
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('users/list.html', users=users)


@users_bp.route('/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create():
    """Create a new user (admin only)."""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        full_name = request.form.get('full_name', '')
        is_admin = request.form.get('is_admin') == 'on'

        if not username or not email or not password:
            flash('All fields are required', 'danger')
            return redirect(url_for('users.create'))

        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
            return redirect(url_for('users.create'))

        if User.query.filter_by(email=email).first():
            flash('Email already exists', 'danger')
            return redirect(url_for('users.create'))

        new_user = User(username=username, email=email, full_name=full_name, is_admin=is_admin)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        flash(f'User {username} created successfully', 'success')
        return redirect(url_for('users.list_users'))

    return render_template('users/create.html')


@users_bp.route('/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit(user_id):
    """Edit a user (admin only)."""
    user = User.query.get_or_404(user_id)

    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        full_name = request.form.get('full_name', '')
        is_admin = request.form.get('is_admin') == 'on'

        if not username or not email:
            flash('Username and email are required', 'danger')
            return redirect(url_for('users.edit', user_id=user_id))

        existing = User.query.filter_by(username=username).first()
        if existing and existing.id != user_id:
            flash('Username already exists', 'danger')
            return redirect(url_for('users.edit', user_id=user_id))

        existing = User.query.filter_by(email=email).first()
        if existing and existing.id != user_id:
            flash('Email already exists', 'danger')
            return redirect(url_for('users.edit', user_id=user_id))

        if user.is_admin and not is_admin:
            if User.query.filter_by(is_admin=True).count() == 1:
                flash('Cannot remove admin role from the last admin', 'danger')
                return redirect(url_for('users.edit', user_id=user_id))

        user.username = username
        user.email = email
        user.full_name = full_name
        user.is_admin = is_admin
        db.session.commit()

        flash(f'User {username} updated successfully', 'success')
        return redirect(url_for('users.list_users'))

    return render_template('users/edit.html', user=user)


@users_bp.route('/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete(user_id):
    """Delete a user (admin only)."""
    user = User.query.get_or_404(user_id)

    if user.is_admin and User.query.filter_by(is_admin=True).count() == 1:
        flash('Cannot delete the last admin user', 'danger')
        return redirect(url_for('users.list_users'))

    if user.id == current_user.id:
        flash('You cannot delete your own account', 'danger')
        return redirect(url_for('users.list_users'))

    username = user.username
    db.session.delete(user)
    db.session.commit()
    flash(f'User {username} deleted successfully', 'success')
    return redirect(url_for('users.list_users'))


@users_bp.route('/<int:user_id>')
@login_required
def view(user_id):
    """View user details."""
    user = User.query.get_or_404(user_id)
    if user.id != current_user.id and not current_user.is_admin:
        flash('You do not have permission to view this profile', 'danger')
        return redirect(url_for('dashboard.index'))
    return render_template('users/view.html', user=user)
