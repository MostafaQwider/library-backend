from app.models.domain import LoanPolicy
from app.extensions import db


class LoanPolicyRepository:
    @staticmethod
    def get_policy():
        # Usually there is only one policy row with ID 1
        return LoanPolicy.query.get(1)

    @staticmethod
    def create_or_update(policy):
        db.session.add(policy)
        db.session.flush()
        return policy
