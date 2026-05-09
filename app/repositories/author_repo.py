from app.models.domain import Author
from app.extensions import db


class AuthorRepository:
    @staticmethod
    def get_all():
        return Author.query.order_by(Author.full_name).all()

    @staticmethod
    def get_by_id(author_id):
        return Author.query.get(author_id)

    @staticmethod
    def get_by_name(full_name):
        return Author.query.filter_by(full_name=full_name).first()

    @staticmethod
    def create(author):
        db.session.add(author)
        db.session.flush()
        return author

    @staticmethod
    def delete(author):
        db.session.delete(author)
