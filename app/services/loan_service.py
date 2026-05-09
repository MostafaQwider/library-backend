from app.repositories.loan_repo import LoanRepository
from app.repositories.user_repo import UserRepository
from app.models.domain import Loan, LoanPolicy
from app.extensions import db
from datetime import datetime, timedelta

class LoanService:
    @staticmethod
    def borrow_book(user_id, book_id, user_role=None):
        user = UserRepository.get_by_id(user_id)
        if not user or not user.role:
            raise ValueError("User or role not found")

        loan_policy = LoanPolicy.query.first()
        if not loan_policy:
            raise ValueError("System error: Loan policy is not configured")

        if user.role.name == 'STUDENT':
            limit = loan_policy.student_max_active_loans
        elif user.role.name == 'FACULTY':
            limit = loan_policy.faculty_max_active_loans
        else:
            raise ValueError("This role is not allowed to borrow books")

        if not user.deposit or user.deposit.status != 'PAID':
            raise ValueError("Deposit must be PAID before borrowing")

        active_loans_count = Loan.query.filter_by(user_id=user_id, status='ACTIVE').count()
        if active_loans_count >= limit:
            raise ValueError("Borrowing limit reached")
            
        copy = LoanRepository.get_available_copy(book_id)
        if not copy:
            raise ValueError("No available copies")
            
        duration = loan_policy.loan_days
        
        try:
            db.session.begin_nested()
            
            loan = Loan(
                user_id=user_id,
                book_id=book_id,
                copy_id=copy.id,
                loaned_at=datetime.utcnow(),
                due_at=datetime.utcnow() + timedelta(days=duration)
            )
            
            copy.status = 'BORROWED'
            db.session.add(loan)
            db.session.commit()
            return loan
        except Exception as e:
            db.session.rollback()
            raise ValueError(f"Transaction failed: {str(e)}")

    @staticmethod
    def return_book(user_id, loan_id, role=None):
        loan = LoanRepository.get_by_id(loan_id)
        if not loan:
            raise ValueError("Loan not found")
            
        if role not in ['ADMIN', 'STAFF', 'LIBRARIAN'] and loan.user_id != user_id:
            raise ValueError("Loan not found")
            
        if loan.returned_at and loan.status == 'RETURNED':
            raise ValueError("Already returned")
            
        try:
            if not loan.returned_at:
                loan.returned_at = datetime.utcnow()
            
            loan.status = 'RETURNED'
            db.session.add(loan) # Explicitly re-add to session
            
            if loan.copy:
                loan.copy.status = 'AVAILABLE'
                db.session.add(loan.copy)
            
            db.session.commit()
            return loan
        except Exception as e:
            db.session.rollback()
            raise ValueError(f"Transaction failed: {str(e)}")

    @staticmethod
    def get_user_loans(user_id, page=1, per_page=10):
        return LoanRepository.get_user_loans(user_id, page, per_page)

    @staticmethod
    def get_all_loans(page=1, per_page=10):
        return LoanRepository.get_all_loans(page, per_page)
