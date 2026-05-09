from app.repositories.loan_policy_repo import LoanPolicyRepository
from app.models.domain import LoanPolicy
from app.extensions import db


class LoanPolicyService:
    @staticmethod
    def get_policy():
        policy = LoanPolicyRepository.get_policy()
        if not policy:
            # Create default policy if not exists
            policy = LoanPolicy(
                id=1,
                deposit_amount=500.00,
                student_max_active_loans=3,
                faculty_max_active_loans=5,
                loan_days=14
            )
            LoanPolicyRepository.create_or_update(policy)
            db.session.commit()
        return policy

    @staticmethod
    def update_policy(data):
        policy = LoanPolicyService.get_policy()
        
        if 'deposit_amount' in data:
            policy.deposit_amount = data['deposit_amount']
        if 'student_max_active_loans' in data:
            policy.student_max_active_loans = data['student_max_active_loans']
        if 'faculty_max_active_loans' in data:
            policy.faculty_max_active_loans = data['faculty_max_active_loans']
        if 'loan_days' in data:
            policy.loan_days = data['loan_days']
            
        db.session.commit()
        return policy
