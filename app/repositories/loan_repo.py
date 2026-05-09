from app.models.domain import Loan, BookCopy, LoanPolicy
from app.extensions import db

class LoanRepository:
    @staticmethod
    def get_user_loans(user_id, page, per_page):
        return Loan.query.filter_by(user_id=user_id).paginate(page=page, per_page=per_page, error_out=False)

    @staticmethod
    def get_all_loans(page, per_page):
        return Loan.query.paginate(page=page, per_page=per_page, error_out=False)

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
    def get_user_policy(role_id):
        return LoanPolicy.query.first()
