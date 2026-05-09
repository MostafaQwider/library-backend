from app.repositories.fine_repo import FineRepository
from app.models.domain import Fine

class FineService:
    @staticmethod
    def get_fines(user_id, role, page=1, per_page=100):
        if role in ['ADMIN', 'STAFF']:
            return FineRepository.get_all_fines(page, per_page)
        return FineRepository.get_user_fines(user_id, page, per_page)

    @staticmethod
    def pay_fine(user_id, fine_id, role=None):
        fine = FineRepository.get_by_id(fine_id)
        if not fine:
            raise ValueError("Fine not found")
            
        # If not admin/staff, must be the owner
        if role not in ['ADMIN', 'STAFF'] and fine.user_id != user_id:
            raise ValueError("Fine not found")

        if fine.status == 'PAID':
            raise ValueError("Fine already paid")
            
        fine.status = 'PAID'
        FineRepository.save()
        return fine

    @staticmethod
    def create_fine(loan_id, user_id, fine_type, amount):
        fine = Fine(loan_id=loan_id, user_id=user_id, fine_type=fine_type, amount=amount)
        return FineRepository.create(fine)
