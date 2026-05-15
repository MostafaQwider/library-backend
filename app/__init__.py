from flask import Flask, jsonify
from flask_cors import CORS
from app.config import Config
from app.extensions import db, bcrypt


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": ["http://localhost:5173", "http://localhost:5174"]}}, supports_credentials=True)

    db.init_app(app)
    bcrypt.init_app(app)

    # ── Blueprints ─────────────────────────────────────────────────────────
    from app.routes.users import users_bp
    from app.routes.books import books_bp
    from app.routes.loans import loans_bp
    from app.routes.fines import fines_bp
    from app.routes.chat import chat_bp
    from app.routes.notifications import notifications_bp
    from app.routes.authors import authors_bp
    from app.routes.publishers import publishers_bp
    from app.routes.categories import categories_bp
    from app.routes.locations import locations_bp
    from app.routes.book_copies import book_copies_bp
    from app.routes.payments import payments_bp
    from app.routes.tags import tags_bp
    from app.routes.faq import faq_bp
    from app.routes.policies import policies_bp
    from app.routes.recommendations import recommendations_bp

    app.register_blueprint(users_bp, url_prefix='/api/users')
    app.register_blueprint(books_bp, url_prefix='/api/books')
    app.register_blueprint(loans_bp, url_prefix='/api/loans')
    app.register_blueprint(fines_bp, url_prefix='/api/fines')
    app.register_blueprint(chat_bp, url_prefix='/api/chat')
    app.register_blueprint(notifications_bp, url_prefix='/api/notifications')
    app.register_blueprint(authors_bp, url_prefix='/api/authors')
    app.register_blueprint(publishers_bp, url_prefix='/api/publishers')
    app.register_blueprint(categories_bp, url_prefix='/api/categories')
    app.register_blueprint(locations_bp, url_prefix='/api/locations')
    app.register_blueprint(book_copies_bp, url_prefix='/api/book-copies')
    app.register_blueprint(payments_bp, url_prefix='/api/payments')
    app.register_blueprint(tags_bp, url_prefix='/api/tags')
    app.register_blueprint(faq_bp, url_prefix='/api/faq')
    app.register_blueprint(policies_bp, url_prefix='/api/policies')
    app.register_blueprint(recommendations_bp, url_prefix='/api/recommendations')

    # ── Global error handler ────────────────────────────────────────────────
    @app.errorhandler(Exception)
    def handle_exception(e):
        return jsonify({"success": False, "message": str(e), "data": {}}), 500

    # ── Seed data ──────────────────────────────────────────────────────────
    with app.app_context():
        from app.utils.seeder import seed_data
        seed_data()

    return app
