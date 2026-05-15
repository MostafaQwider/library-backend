from app.models.domain import FaqKb
from app.extensions import db


class FaqRepository:
    @staticmethod
    def get_all():
        return FaqKb.query.all()

    @staticmethod
    def get_by_id(faq_id):
        return FaqKb.query.get(faq_id)

    @staticmethod
    def create(faq):
        db.session.add(faq)
        db.session.flush()
        return faq

    @staticmethod
    def delete(faq):
        db.session.delete(faq)

    @staticmethod
    def find_by_question(question):
        return FaqKb.query.filter(FaqKb.question.ilike(f'%{question}%')).first()
