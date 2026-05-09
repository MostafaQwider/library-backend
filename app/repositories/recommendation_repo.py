from app.models.domain import Recommendation
from app.extensions import db


class RecommendationRepository:
    @staticmethod
    def get_all():
        return Recommendation.query.order_by(Recommendation.generated_at.desc()).all()

    @staticmethod
    def get_by_user(user_id):
        return Recommendation.query.filter_by(user_id=user_id).order_by(Recommendation.score.desc()).all()

    @staticmethod
    def get_by_id(rec_id):
        return Recommendation.query.get(rec_id)

    @staticmethod
    def create(recommendation):
        db.session.add(recommendation)
        db.session.flush()
        return recommendation

    @staticmethod
    def delete(recommendation):
        db.session.delete(recommendation)
