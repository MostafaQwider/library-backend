from app.repositories.user_deposit_repo import UserDepositRepository
from app.repositories.payment_repo import PaymentRepository
from app.extensions import db

class PaymentService:
    @staticmethod
    def confirm_deposit(user_id: int, amount: float):
        try:
            # 1. Fetch user_deposit
            deposit = UserDepositRepository.get_by_user_id(user_id)
            
            # 2. If NOT exists -> create it with status = NOT_PAID
            if not deposit:
                # We use the amount provided for the deposit record as well
                deposit = UserDepositRepository.create(user_id, amount, 'SYP', 'NOT_PAID')
                # Flush to ensure it's in the session and accessible
                db.session.flush()
            
            # 3. If status already PAID -> prevent duplicate payment
            if deposit.status == 'PAID':
                raise ValueError("Deposit already PAID")
            
            # 4. Create payment record
            PaymentRepository.create_payment(user_id, amount, 'DEPOSIT')
            
            # 5. Update user_deposits.status -> PAID
            UserDepositRepository.update_status(user_id, 'PAID')
            
            # 6. Commit transaction
            db.session.commit()
            return True
            
        except Exception as e:
            # Rollback on error
            db.session.rollback()
            raise e
