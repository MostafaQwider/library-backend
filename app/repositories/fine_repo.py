from app.models.domain import Fine
from app.extensions import db

class FineRepository:
    @staticmethod
    def get_all_fines(page, per_page):
        return Fine.query.paginate(page=page, per_page=per_page, error_out=False)

    @staticmethod
    def get_user_fines(user_id, page, per_page):
        return Fine.query.filter_by(user_id=user_id).paginate(page=page, per_page=per_page, error_out=False)

    @staticmethod
    def get_by_id(fine_id):
        return Fine.query.get(fine_id)

    @staticmethod
    def save():
        db.session.commit()

    @staticmethod
    def create(fine):
        db.session.add(fine)
        db.session.commit()
        return fine
