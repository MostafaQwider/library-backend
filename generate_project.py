import os

files = {
    "requirements.txt": """Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-Bcrypt==1.0.1
PyJWT==2.8.0
mysql-connector-python==8.2.0
marshmallow==3.20.1
""",
    "run.py": """from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
""",
    "app/extensions.py": """from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt

db = SQLAlchemy()
bcrypt = Bcrypt()
""",
    "app/config/__init__.py": """import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'super-secret-key')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'mysql+mysqlconnector://root:password@localhost/library_db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
""",
    "app/__init__.py": """from flask import Flask, jsonify
from app.config import Config
from app.extensions import db, bcrypt

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    bcrypt.init_app(app)

    from app.routes.users import users_bp
    from app.routes.books import books_bp
    from app.routes.loans import loans_bp
    from app.routes.fines import fines_bp
    from app.routes.chat import chat_bp
    from app.routes.notifications import notifications_bp

    app.register_blueprint(users_bp, url_prefix='/api/users')
    app.register_blueprint(books_bp, url_prefix='/api/books')
    app.register_blueprint(loans_bp, url_prefix='/api/loans')
    app.register_blueprint(fines_bp, url_prefix='/api/fines')
    app.register_blueprint(chat_bp, url_prefix='/api/chat')
    app.register_blueprint(notifications_bp, url_prefix='/api/notifications')

    @app.errorhandler(Exception)
    def handle_exception(e):
        return jsonify({"success": False, "message": str(e), "data": {}}), 500

    return app
""",
    "app/models/__init__.py": """from .domain import User, Book, Loan, Fine, Notification, ChatSession, ChatMessage, Recommendation, Category, Tag, Author, Publisher, Location, BookCopy, BorrowPolicy, BorrowingLimit
""",
    "app/models/domain.py": """from app.extensions import db
from datetime import datetime

book_authors = db.Table('book_authors',
    db.Column('book_id', db.Integer, db.ForeignKey('books.id'), primary_key=True),
    db.Column('author_id', db.Integer, db.ForeignKey('authors.id'), primary_key=True)
)

user_interests = db.Table('user_interests',
    db.Column('user_id', db.Integer, db.ForeignKey('users.id'), primary_key=True),
    db.Column('category_id', db.Integer, db.ForeignKey('categories.id'), primary_key=True)
)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    loans = db.relationship('Loan', backref='user', lazy='dynamic')
    fines = db.relationship('Fine', backref='user', lazy='dynamic')

class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

class Publisher(db.Model):
    __tablename__ = 'publishers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

class Author(db.Model):
    __tablename__ = 'authors'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

class Tag(db.Model):
    __tablename__ = 'tags'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)

class Location(db.Model):
    __tablename__ = 'locations'
    id = db.Column(db.Integer, primary_key=True)
    shelf = db.Column(db.String(50), nullable=False)

class Book(db.Model):
    __tablename__ = 'books'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    isbn = db.Column(db.String(20), unique=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    publisher_id = db.Column(db.Integer, db.ForeignKey('publishers.id'))
    
    category = db.relationship('Category', lazy='joined')
    publisher = db.relationship('Publisher', lazy='joined')
    authors = db.relationship('Author', secondary=book_authors, lazy='select')
    copies = db.relationship('BookCopy', backref='book', lazy='select')

class BookCopy(db.Model):
    __tablename__ = 'book_copies'
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    status = db.Column(db.String(50), default='AVAILABLE')
    location_id = db.Column(db.Integer, db.ForeignKey('locations.id'))

class Loan(db.Model):
    __tablename__ = 'loans'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    copy_id = db.Column(db.Integer, db.ForeignKey('book_copies.id'), nullable=False)
    borrowed_at = db.Column(db.DateTime, default=datetime.utcnow)
    due_at = db.Column(db.DateTime, nullable=False)
    returned_at = db.Column(db.DateTime)
    
    copy = db.relationship('BookCopy', lazy='joined')

class Fine(db.Model):
    __tablename__ = 'fines'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    loan_id = db.Column(db.Integer, db.ForeignKey('loans.id'))
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(50), default='UNPAID')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ChatSession(db.Model):
    __tablename__ = 'chat_sessions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(50), default='OPEN')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('chat_sessions.id'), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Recommendation(db.Model):
    __tablename__ = 'recommendations'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    reason = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class BorrowPolicy(db.Model):
    __tablename__ = 'borrow_policies'
    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(50), nullable=False)
    max_books = db.Column(db.Integer, nullable=False)
    loan_duration_days = db.Column(db.Integer, nullable=False)

class BorrowingLimit(db.Model):
    __tablename__ = 'borrowing_limits'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    current_borrowed = db.Column(db.Integer, default=0)
""",
    "app/schemas/__init__.py": """from marshmallow import Schema, fields

class UserSchema(Schema):
    id = fields.Int(dump_only=True)
    role = fields.Str()
    email = fields.Email()
    name = fields.Str()

class CategorySchema(Schema):
    id = fields.Int()
    name = fields.Str()

class PublisherSchema(Schema):
    id = fields.Int()
    name = fields.Str()

class BookSchema(Schema):
    id = fields.Int()
    title = fields.Str()
    isbn = fields.Str()
    category = fields.Nested(CategorySchema)
    publisher = fields.Nested(PublisherSchema)

class BookDetailSchema(BookSchema):
    pass

class LoanSchema(Schema):
    id = fields.Int()
    user_id = fields.Int()
    copy_id = fields.Int()
    borrowed_at = fields.DateTime()
    due_at = fields.DateTime()
    returned_at = fields.DateTime()

class FineSchema(Schema):
    id = fields.Int()
    loan_id = fields.Int()
    amount = fields.Float()
    status = fields.Str()
    created_at = fields.DateTime()

class ChatSessionSchema(Schema):
    id = fields.Int()
    status = fields.Str()
    created_at = fields.DateTime()

class ChatMessageSchema(Schema):
    id = fields.Int()
    sender_id = fields.Int()
    message = fields.Str()
    created_at = fields.DateTime()

class NotificationSchema(Schema):
    id = fields.Int()
    message = fields.Str()
    is_read = fields.Bool()
    created_at = fields.DateTime()
""",
    "app/repositories/__init__.py": "",
    "app/repositories/user_repo.py": """from app.models.domain import User
from app.extensions import db

class UserRepository:
    @staticmethod
    def get_by_email(email):
        return User.query.filter_by(email=email).first()
        
    @staticmethod
    def get_by_id(user_id):
        return User.query.get(user_id)

    @staticmethod
    def create(user):
        db.session.add(user)
        db.session.commit()
        return user
""",
    "app/repositories/book_repo.py": """from app.models.domain import Book

class BookRepository:
    @staticmethod
    def get_paginated(page, per_page):
        return Book.query.paginate(page=page, per_page=per_page, error_out=False)

    @staticmethod
    def get_by_id(book_id):
        return Book.query.get(book_id)

    @staticmethod
    def search(query, page, per_page):
        return Book.query.filter(Book.title.ilike(f'%{query}%')).paginate(page=page, per_page=per_page, error_out=False)
""",
    "app/repositories/loan_repo.py": """from app.models.domain import Loan, BookCopy, BorrowPolicy, BorrowingLimit
from app.extensions import db

class LoanRepository:
    @staticmethod
    def get_user_loans(user_id, page, per_page):
        return Loan.query.filter_by(user_id=user_id).paginate(page=page, per_page=per_page, error_out=False)

    @staticmethod
    def create_loan(loan):
        db.session.add(loan)
        db.session.commit()
        return loan

    @staticmethod
    def get_by_id(loan_id):
        return Loan.query.get(loan_id)
        
    @staticmethod
    def save():
        db.session.commit()
        
    @staticmethod
    def get_available_copy(book_id):
        return BookCopy.query.filter_by(book_id=book_id, status='AVAILABLE').first()
        
    @staticmethod
    def get_user_policy(role):
        return BorrowPolicy.query.filter_by(role=role).first()
        
    @staticmethod
    def get_borrowing_limit(user_id):
        return BorrowingLimit.query.filter_by(user_id=user_id).first()
""",
    "app/repositories/fine_repo.py": """from app.models.domain import Fine
from app.extensions import db

class FineRepository:
    @staticmethod
    def get_user_fines(user_id, page, per_page):
        return Fine.query.filter_by(user_id=user_id).paginate(page=page, per_page=per_page, error_out=False)

    @staticmethod
    def get_by_id(fine_id):
        return Fine.query.get(fine_id)

    @staticmethod
    def save():
        db.session.commit()
""",
    "app/repositories/chat_repo.py": """from app.models.domain import ChatSession, ChatMessage
from app.extensions import db

class ChatRepository:
    @staticmethod
    def create_session(session):
        db.session.add(session)
        db.session.commit()
        return session

    @staticmethod
    def create_message(message):
        db.session.add(message)
        db.session.commit()
        return message

    @staticmethod
    def get_session_messages(session_id, page, per_page):
        return ChatMessage.query.filter_by(session_id=session_id).order_by(ChatMessage.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
""",
    "app/repositories/notification_repo.py": """from app.models.domain import Notification

class NotificationRepository:
    @staticmethod
    def get_user_notifications(user_id, page, per_page):
        return Notification.query.filter_by(user_id=user_id).order_by(Notification.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
""",
    "app/services/__init__.py": "",
    "app/services/user_service.py": """from app.repositories.user_repo import UserRepository
from app.models.domain import User
from app.extensions import bcrypt
import jwt
from flask import current_app
from datetime import datetime, timedelta

class UserService:
    @staticmethod
    def register(data):
        if UserRepository.get_by_email(data['email']):
            raise ValueError("Email already in use")
        
        hashed = bcrypt.generate_password_hash(data['password']).decode('utf-8')
        user = User(
            email=data['email'],
            password_hash=hashed,
            name=data['name'],
            role=data.get('role', 'STUDENT')
        )
        return UserRepository.create(user)

    @staticmethod
    def login(email, password):
        user = UserRepository.get_by_email(email)
        if not user or not bcrypt.check_password_hash(user.password_hash, password):
            raise ValueError("Invalid credentials")

        token = jwt.encode({
            'user_id': user.id,
            'role': user.role,
            'exp': datetime.utcnow() + timedelta(days=1)
        }, current_app.config['SECRET_KEY'], algorithm='HS256')
        
        return token, user
""",
    "app/services/book_service.py": """from app.repositories.book_repo import BookRepository

class BookService:
    @staticmethod
    def list_books(page=1, per_page=10):
        return BookRepository.get_paginated(page, per_page)

    @staticmethod
    def get_book(book_id):
        book = BookRepository.get_by_id(book_id)
        if not book:
            raise ValueError("Book not found")
        return book

    @staticmethod
    def search_books(query, page=1, per_page=10):
        return BookRepository.search(query, page, per_page)
""",
    "app/services/loan_service.py": """from app.repositories.loan_repo import LoanRepository
from app.models.domain import Loan
from datetime import datetime, timedelta

class LoanService:
    @staticmethod
    def borrow_book(user_id, book_id, user_role):
        policy = LoanRepository.get_user_policy(user_role)
        limit = LoanRepository.get_borrowing_limit(user_id)
        
        if limit and policy and limit.current_borrowed >= policy.max_books:
            raise ValueError("Borrowing limit reached")
            
        copy = LoanRepository.get_available_copy(book_id)
        if not copy:
            raise ValueError("No available copies")
            
        duration = policy.loan_duration_days if policy else 14
        
        loan = Loan(
            user_id=user_id,
            copy_id=copy.id,
            due_at=datetime.utcnow() + timedelta(days=duration)
        )
        
        copy.status = 'BORROWED'
        if limit:
            limit.current_borrowed += 1
            
        LoanRepository.create_loan(loan)
        return loan

    @staticmethod
    def return_book(user_id, loan_id):
        loan = LoanRepository.get_by_id(loan_id)
        if not loan or loan.user_id != user_id:
            raise ValueError("Loan not found")
            
        if loan.returned_at:
            raise ValueError("Already returned")
            
        loan.returned_at = datetime.utcnow()
        loan.copy.status = 'AVAILABLE'
        
        limit = LoanRepository.get_borrowing_limit(user_id)
        if limit and limit.current_borrowed > 0:
            limit.current_borrowed -= 1
            
        LoanRepository.save()
        return loan

    @staticmethod
    def get_user_loans(user_id, page=1, per_page=10):
        return LoanRepository.get_user_loans(user_id, page, per_page)
""",
    "app/services/fine_service.py": """from app.repositories.fine_repo import FineRepository

class FineService:
    @staticmethod
    def get_user_fines(user_id, page=1, per_page=10):
        return FineRepository.get_user_fines(user_id, page, per_page)

    @staticmethod
    def pay_fine(user_id, fine_id):
        fine = FineRepository.get_by_id(fine_id)
        if not fine or fine.user_id != user_id:
            raise ValueError("Fine not found")
        if fine.status == 'PAID':
            raise ValueError("Fine already paid")
            
        fine.status = 'PAID'
        FineRepository.save()
        return fine
""",
    "app/services/chat_service.py": """from app.repositories.chat_repo import ChatRepository
from app.models.domain import ChatSession, ChatMessage

class ChatService:
    @staticmethod
    def create_session(user_id):
        session = ChatSession(user_id=user_id)
        return ChatRepository.create_session(session)

    @staticmethod
    def send_message(user_id, session_id, text):
        msg = ChatMessage(session_id=session_id, sender_id=user_id, message=text)
        return ChatRepository.create_message(msg)

    @staticmethod
    def get_messages(session_id, page=1, per_page=20):
        return ChatRepository.get_session_messages(session_id, page, per_page)
""",
    "app/services/notification_service.py": """from app.repositories.notification_repo import NotificationRepository

class NotificationService:
    @staticmethod
    def get_user_notifications(user_id, page=1, per_page=10):
        return NotificationRepository.get_user_notifications(user_id, page, per_page)
""",
    "app/routes/__init__.py": "",
    "app/routes/auth_middleware.py": """from functools import wraps
from flask import request, jsonify, current_app
import jwt

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            parts = request.headers['Authorization'].split()
            if len(parts) == 2 and parts[0] == 'Bearer':
                token = parts[1]
                
        if not token:
            return jsonify({'success': False, 'message': 'Token missing', 'data': {}}), 401
            
        try:
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user_id = data['user_id']
            current_user_role = data['role']
        except Exception:
            return jsonify({'success': False, 'message': 'Token invalid', 'data': {}}), 401
            
        return f(current_user_id, current_user_role, *args, **kwargs)
    return decorated
""",
    "app/routes/users.py": """from flask import Blueprint, request, jsonify
from app.services.user_service import UserService
from app.schemas import UserSchema
from app.routes.auth_middleware import token_required

users_bp = Blueprint('users', __name__)

@users_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        user = UserService.register(data)
        return jsonify({"success": True, "message": "User registered", "data": UserSchema().dump(user)}), 201
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400

@users_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        token, user = UserService.login(data['email'], data['password'])
        return jsonify({"success": True, "message": "Login successful", "data": {"token": token, "user": UserSchema().dump(user)}})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 401

@users_bp.route('/profile', methods=['GET'])
@token_required
def profile(current_user_id, current_user_role):
    from app.repositories.user_repo import UserRepository
    user = UserRepository.get_by_id(current_user_id)
    return jsonify({"success": True, "message": "Profile fetched", "data": UserSchema().dump(user)})
""",
    "app/routes/books.py": """from flask import Blueprint, request, jsonify
from app.services.book_service import BookService
from app.schemas import BookSchema, BookDetailSchema

books_bp = Blueprint('books', __name__)

@books_bp.route('', methods=['GET'])
def get_books():
    page = request.args.get('page', 1, type=int)
    paginated = BookService.list_books(page)
    return jsonify({"success": True, "message": "Books fetched", "data": {"items": BookSchema(many=True).dump(paginated.items), "total": paginated.total}})

@books_bp.route('/<int:id>', methods=['GET'])
def get_book(id):
    try:
        book = BookService.get_book(id)
        return jsonify({"success": True, "message": "Book fetched", "data": BookDetailSchema().dump(book)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404

@books_bp.route('/search', methods=['GET'])
def search_books():
    query = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    paginated = BookService.search_books(query, page)
    return jsonify({"success": True, "message": "Search results", "data": {"items": BookSchema(many=True).dump(paginated.items), "total": paginated.total}})
""",
    "app/routes/loans.py": """from flask import Blueprint, request, jsonify
from app.services.loan_service import LoanService
from app.schemas import LoanSchema
from app.routes.auth_middleware import token_required

loans_bp = Blueprint('loans', __name__)

@loans_bp.route('/borrow', methods=['POST'])
@token_required
def borrow_book(current_user_id, current_user_role):
    try:
        data = request.get_json()
        loan = LoanService.borrow_book(current_user_id, data['book_id'], current_user_role)
        return jsonify({"success": True, "message": "Book borrowed", "data": LoanSchema().dump(loan)}), 201
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400

@loans_bp.route('/<int:id>/return', methods=['POST'])
@token_required
def return_book(current_user_id, current_user_role, id):
    try:
        loan = LoanService.return_book(current_user_id, id)
        return jsonify({"success": True, "message": "Book returned", "data": LoanSchema().dump(loan)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400

@loans_bp.route('', methods=['GET'])
@token_required
def my_loans(current_user_id, current_user_role):
    page = request.args.get('page', 1, type=int)
    paginated = LoanService.get_user_loans(current_user_id, page)
    return jsonify({"success": True, "message": "Loans fetched", "data": {"items": LoanSchema(many=True).dump(paginated.items), "total": paginated.total}})
""",
    "app/routes/fines.py": """from flask import Blueprint, request, jsonify
from app.services.fine_service import FineService
from app.schemas import FineSchema
from app.routes.auth_middleware import token_required

fines_bp = Blueprint('fines', __name__)

@fines_bp.route('', methods=['GET'])
@token_required
def my_fines(current_user_id, current_user_role):
    page = request.args.get('page', 1, type=int)
    paginated = FineService.get_user_fines(current_user_id, page)
    return jsonify({"success": True, "message": "Fines fetched", "data": {"items": FineSchema(many=True).dump(paginated.items), "total": paginated.total}})

@fines_bp.route('/<int:id>/pay', methods=['POST'])
@token_required
def pay_fine(current_user_id, current_user_role, id):
    try:
        fine = FineService.pay_fine(current_user_id, id)
        return jsonify({"success": True, "message": "Fine paid", "data": FineSchema().dump(fine)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400
""",
    "app/routes/chat.py": """from flask import Blueprint, request, jsonify
from app.services.chat_service import ChatService
from app.schemas import ChatSessionSchema, ChatMessageSchema
from app.routes.auth_middleware import token_required

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/sessions', methods=['POST'])
@token_required
def create_session(current_user_id, current_user_role):
    session = ChatService.create_session(current_user_id)
    return jsonify({"success": True, "message": "Session created", "data": ChatSessionSchema().dump(session)}), 201

@chat_bp.route('/sessions/<int:session_id>/messages', methods=['POST'])
@token_required
def send_message(current_user_id, current_user_role, session_id):
    data = request.get_json()
    msg = ChatService.send_message(current_user_id, session_id, data['message'])
    return jsonify({"success": True, "message": "Message sent", "data": ChatMessageSchema().dump(msg)}), 201

@chat_bp.route('/sessions/<int:session_id>/messages', methods=['GET'])
@token_required
def get_messages(current_user_id, current_user_role, session_id):
    page = request.args.get('page', 1, type=int)
    paginated = ChatService.get_messages(session_id, page)
    return jsonify({"success": True, "message": "Messages fetched", "data": {"items": ChatMessageSchema(many=True).dump(paginated.items), "total": paginated.total}})
""",
    "app/routes/notifications.py": """from flask import Blueprint, request, jsonify
from app.services.notification_service import NotificationService
from app.schemas import NotificationSchema
from app.routes.auth_middleware import token_required

notifications_bp = Blueprint('notifications', __name__)

@notifications_bp.route('', methods=['GET'])
@token_required
def my_notifications(current_user_id, current_user_role):
    page = request.args.get('page', 1, type=int)
    paginated = NotificationService.get_user_notifications(current_user_id, page)
    return jsonify({"success": True, "message": "Notifications fetched", "data": {"items": NotificationSchema(many=True).dump(paginated.items), "total": paginated.total}})
"""
}

base_path = r"c:\\Users\\mostafa\\backend\\library-backend"

for filepath, content in files.items():
    full_path = os.path.join(base_path, filepath.replace('/', '\\'))
    directory = os.path.dirname(full_path)
    if directory and not os.path.exists(directory):
        os.makedirs(directory)
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)

print("Setup Complete")
