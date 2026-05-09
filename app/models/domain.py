from app.extensions import db
from datetime import datetime

# Association tables for Many-to-Many relationships
book_authors = db.Table('book_authors',
    db.Column('book_id', db.BigInteger, db.ForeignKey('books.id', ondelete='CASCADE'), primary_key=True),
    db.Column('author_id', db.BigInteger, db.ForeignKey('authors.id', ondelete='CASCADE'), primary_key=True)
)

user_interests = db.Table('user_interests',
    db.Column('user_id', db.BigInteger, db.ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    db.Column('tag_id', db.BigInteger, db.ForeignKey('tags.id', ondelete='CASCADE'), primary_key=True),
    db.Column('weight', db.Integer, default=1)
)

faq_tags = db.Table('faq_tags',
    db.Column('faq_id', db.BigInteger, db.ForeignKey('faq_kb.id', ondelete='CASCADE'), primary_key=True),
    db.Column('tag_id', db.BigInteger, db.ForeignKey('tags.id', ondelete='CASCADE'), primary_key=True)
)

class Role(db.Model):
    __tablename__ = 'roles'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), unique=True, nullable=False)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    full_name = db.Column(db.String(200), nullable=False)
    university_number = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    phone = db.Column(db.String(50))
    password = db.Column(db.String(255))
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'))
    status = db.Column(db.Enum('ACTIVE', 'SUSPENDED'), default='ACTIVE')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    role = db.relationship('Role', backref=db.backref('users', lazy='dynamic'))
    loans = db.relationship('Loan', backref='user', lazy='dynamic')
    fines = db.relationship('Fine', backref='user', lazy='dynamic')
    interests = db.relationship('Tag', secondary=user_interests, lazy='subquery')

class Author(db.Model):
    __tablename__ = 'authors'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    full_name = db.Column(db.String(200), nullable=False)

class Publisher(db.Model):
    __tablename__ = 'publishers'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String(200), unique=True, nullable=False)

class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String(200), unique=True, nullable=False)
    parent_id = db.Column(db.BigInteger, db.ForeignKey('categories.id'))
    
    subcategories = db.relationship('Category', backref=db.backref('parent', remote_side=[id]))

class Tag(db.Model):
    __tablename__ = 'tags'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class Location(db.Model):
    __tablename__ = 'locations'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    library_name = db.Column(db.String(200))
    floor = db.Column(db.String(20))
    section = db.Column(db.String(50))
    aisle = db.Column(db.String(50))
    shelf = db.Column(db.String(50))
    position = db.Column(db.String(50))

class Book(db.Model):
    __tablename__ = 'books'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    isbn = db.Column(db.String(20), unique=True)
    title = db.Column(db.String(300), nullable=False)
    summary = db.Column(db.Text)
    description = db.Column(db.Text)
    language = db.Column(db.String(50))
    publish_year = db.Column(db.Integer)
    publisher_id = db.Column(db.BigInteger, db.ForeignKey('publishers.id'))
    category_id = db.Column(db.BigInteger, db.ForeignKey('categories.id'))
    cover_image_url = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    publisher = db.relationship('Publisher', backref=db.backref('books', lazy='dynamic'))
    category = db.relationship('Category', backref=db.backref('books', lazy='dynamic'))
    authors = db.relationship('Author', secondary=book_authors, lazy='subquery', backref=db.backref('books', lazy='dynamic'))
    copies = db.relationship('BookCopy', backref='book', lazy='select', cascade='all, delete-orphan')

class BookCopy(db.Model):
    __tablename__ = 'book_copies'
    __table_args__ = (
        db.Index('ix_book_copies_book_id', 'book_id'),
        db.Index('ix_book_copies_location_id', 'location_id'),
    )
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    book_id = db.Column(db.BigInteger, db.ForeignKey('books.id'), nullable=False)
    copy_code = db.Column(db.String(50), unique=True)
    barcode_value = db.Column(db.String(100), unique=True)
    status = db.Column(db.Enum('AVAILABLE', 'BORROWED', 'LOST', 'DAMAGED', 'MAINTENANCE'), default='AVAILABLE')
    location_id = db.Column(db.BigInteger, db.ForeignKey('locations.id'))
    acquired_at = db.Column(db.Date)

    location = db.relationship('Location', backref=db.backref('copies', lazy='dynamic'))



class UserDeposit(db.Model):
    __tablename__ = 'user_deposits'
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.id'), primary_key=True)
    deposit_amount = db.Column(db.Numeric(10, 2), default=500.00)
    currency = db.Column(db.String(10), default='SYP')
    status = db.Column(db.Enum('NOT_PAID', 'PAID', 'REFUNDED', 'FORFEITED'), default='NOT_PAID')

    user = db.relationship('User', backref=db.backref('deposit', uselist=False))

class Loan(db.Model):
    __tablename__ = 'loans'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    book_id = db.Column(db.BigInteger, db.ForeignKey('books.id'))
    copy_id = db.Column(db.BigInteger, db.ForeignKey('book_copies.id'))
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.id'))
    loaned_at = db.Column(db.DateTime)
    due_at = db.Column(db.DateTime)
    returned_at = db.Column(db.DateTime)
    status = db.Column(db.Enum('ACTIVE', 'RETURNED', 'OVERDUE', 'LOST'), default='ACTIVE')

    book = db.relationship('Book', backref=db.backref('loans', lazy='dynamic', cascade='all, delete-orphan'))
    copy = db.relationship('BookCopy', backref=db.backref('loans', lazy='dynamic', cascade='all, delete-orphan'))

class Fine(db.Model):
    __tablename__ = 'fines'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    loan_id = db.Column(db.BigInteger, db.ForeignKey('loans.id'))
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.id'))
    fine_type = db.Column(db.Enum('OVERDUE', 'LOST', 'DAMAGE'))
    amount = db.Column(db.Numeric(10, 2))
    status = db.Column(db.Enum('UNPAID', 'PAID', 'WAIVED'), default='UNPAID')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    loan = db.relationship('Loan', backref=db.backref('fines', lazy='dynamic'))

class Payment(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.id'))
    amount = db.Column(db.Numeric(10, 2))
    payment_type = db.Column(db.Enum('DEPOSIT', 'FINE_PAYMENT'))
    status = db.Column(db.Enum('PAID', 'PENDING'), default='PAID')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('payments', lazy='dynamic'))

class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.id'))
    type = db.Column(db.Enum('DUE_SOON', 'OVERDUE', 'FINE_ISSUED', 'LOAN_RECEIPT'))
    subject = db.Column(db.String(300))
    body = db.Column(db.Text)
    status = db.Column(db.Enum('PENDING', 'SENT', 'FAILED'), default='PENDING')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('notifications', lazy='dynamic'))

class ChatSession(db.Model):
    __tablename__ = 'chat_sessions'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.id'))
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime)

    user = db.relationship('User', backref=db.backref('chat_sessions', lazy='dynamic'))

class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    session_id = db.Column(db.BigInteger, db.ForeignKey('chat_sessions.id'))
    sender = db.Column(db.Enum('USER', 'BOT'))
    message_text = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    session = db.relationship('ChatSession', backref=db.backref('messages', lazy='dynamic'))

class FaqKb(db.Model):
    __tablename__ = 'faq_kb'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    question = db.Column(db.String(300))
    answer = db.Column(db.Text)
    
    tags = db.relationship('Tag', secondary=faq_tags, lazy='subquery', backref=db.backref('faqs', lazy='dynamic'))

class Recommendation(db.Model):
    __tablename__ = 'recommendations'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.id'))
    book_id = db.Column(db.BigInteger, db.ForeignKey('books.id'))
    rating = db.Column(db.Numeric(3, 1))
    score = db.Column(db.Float)
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('recommendations', lazy='dynamic'))
    book = db.relationship('Book', backref=db.backref('recommendations', lazy='dynamic'))

class LoanPolicy(db.Model):
    __tablename__ = 'loan_policy'
    id = db.Column(db.Integer, primary_key=True)
    deposit_amount = db.Column(db.Numeric(10, 2))
    student_max_active_loans = db.Column(db.Integer)
    faculty_max_active_loans = db.Column(db.Integer)
    loan_days = db.Column(db.Integer)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
