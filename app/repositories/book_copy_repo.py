from app.models.domain import BookCopy
from app.extensions import db


class BookCopyRepository:
    @staticmethod
    def get_by_id(copy_id):
        return BookCopy.query.get(copy_id)

    @staticmethod
    def get_by_book_id(book_id):
        return BookCopy.query.filter_by(book_id=book_id).all()

    @staticmethod
    def get_by_copy_code(copy_code):
        return BookCopy.query.filter_by(copy_code=copy_code).first()

    @staticmethod
    def get_by_barcode(barcode_value):
        return BookCopy.query.filter_by(barcode_value=barcode_value).first()

    @staticmethod
    def create(copy):
        db.session.add(copy)
        db.session.flush()
        return copy

    @staticmethod
    def delete(copy):
        db.session.delete(copy)
