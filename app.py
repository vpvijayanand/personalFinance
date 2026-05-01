from flask import Flask, redirect, url_for
from flask_login import current_user, LoginManager
from flask_migrate import Migrate
import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()

login_manager = LoginManager()
migrate = Migrate()


def create_app():
    app = Flask(__name__)

    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')

    db_user = os.getenv('DB_USER', 'postgres')
    db_password = quote_plus(os.getenv('DB_PASSWORD', 'postgres'))
    db_host = os.getenv('DB_HOST', 'localhost')
    db_port = os.getenv('DB_PORT', '5432')
    db_name = os.getenv('DB_NAME', 'financial_db')

    app.config['SQLALCHEMY_DATABASE_URI'] = f'postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))

    upload_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.getenv('UPLOAD_FOLDER', 'uploads'))
    app.config['UPLOAD_FOLDER'] = upload_folder
    os.makedirs(upload_folder, exist_ok=True)

    # Initialize extensions
    from models import db
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    migrate.init_app(app, db)

    # ── Indian number format Jinja2 filters ──────────────────────────────
    from utils import format_inr

    app.jinja_env.filters['inr'] = lambda v: format_inr(v, 0)
    app.jinja_env.filters['inr2'] = lambda v: format_inr(v, 2)

    with app.app_context():
        from models import User

        @login_manager.user_loader
        def load_user(user_id):
            return User.query.get(int(user_id))

        # Create tables
        db.create_all()

        # Seed database
        from seeds import seed_all
        seed_all()

    # Home route
    @app.route('/')
    def home():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard.index'))
        return redirect(url_for('auth.login'))

    # Register all blueprints
    from routes.auth import auth_bp
    from routes.users import users_bp
    from routes.dashboard import dashboard_bp
    from routes.accounts import accounts_bp
    from routes.income import income_bp
    from routes.expenses import expenses_bp
    from routes.investments import investments_bp
    from routes.insurance import insurance_bp
    from routes.liabilities import liabilities_bp
    from routes.transfers import transfers_bp
    from routes.recurring import recurring_bp
    from routes.planning import planning_bp
    from routes.notifications import notifications_bp
    from routes.reports import reports_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(accounts_bp)
    app.register_blueprint(income_bp)
    app.register_blueprint(expenses_bp)
    app.register_blueprint(investments_bp)
    app.register_blueprint(insurance_bp)
    app.register_blueprint(liabilities_bp)
    app.register_blueprint(transfers_bp)
    app.register_blueprint(recurring_bp)
    app.register_blueprint(planning_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(reports_bp)

    # Context processors - available in all templates
    @app.context_processor
    def inject_notifications():
        if current_user.is_authenticated:
            from models import Notification
            unread_count = Notification.query.filter_by(
                user_id=current_user.id, is_read=False
            ).count()
            return dict(unread_notification_count=unread_count)
        return dict(unread_notification_count=0)

    # Start background scheduler
    from scheduler import init_scheduler
    init_scheduler(app)

    return app


if __name__ == '__main__':
    app = create_app()
    print("\n🚀 Personal Finance Manager is running!")
    print("📍 Open http://localhost:5000 in your browser")
    print("🔓 Login with admin / admin123\n")
    app.run(debug=True, use_reloader=False)
