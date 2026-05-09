from app.repositories.recommendation_repo import RecommendationRepository
from app.models.domain import Recommendation
from app.extensions import db


class RecommendationService:
    @staticmethod
    def list_recommendations():
        return RecommendationRepository.get_all()

    @staticmethod
    def get_user_recommendations(user_id):
        return RecommendationRepository.get_by_user(user_id)

    @staticmethod
    def create_recommendation(data):
        user_id = data.get('user_id')
        book_id = data.get('book_id')
        rating = data.get('rating')
        score = data.get('score', 0.0)
        
        if not user_id or not book_id:
            raise ValueError("user_id and book_id are required")
            
        recommendation = Recommendation(
            user_id=user_id,
            book_id=book_id,
            rating=rating,
            score=score
        )
        RecommendationRepository.create(recommendation)
        db.session.commit()
        return recommendation

    @staticmethod
    def delete_recommendation(rec_id):
        rec = RecommendationRepository.get_by_id(rec_id)
        if not rec:
            raise ValueError("Recommendation not found")
        RecommendationRepository.delete(rec)
        db.session.commit()
