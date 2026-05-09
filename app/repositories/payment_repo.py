from app.models.domain import Payment
from app.extensions import db

class PaymentRepository:
    @staticmethod
    def create_payment(user_id, amount, payment_type):
        payment = Payment(
            user_id=user_id,
            amount=amount,
            payment_type=payment_type,
            status='PAID'
        )
        db.session.add(payment)
        return payment
