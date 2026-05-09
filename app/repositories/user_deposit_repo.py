from app.models.domain import UserDeposit
from app.extensions import db

class UserDepositRepository:
    @staticmethod
    def get_by_user_id(user_id):
        return UserDeposit.query.get(user_id)

    @staticmethod
    def create(user_id, amount, currency, status='NOT_PAID'):
        deposit = UserDeposit(
            user_id=user_id,
            deposit_amount=amount,
            currency=currency,
            status=status
        )
        db.session.add(deposit)
        return deposit

    @staticmethod
    def update_status(user_id, status):
        deposit = UserDeposit.query.get(user_id)
        if deposit:
            deposit.status = status
        return deposit
