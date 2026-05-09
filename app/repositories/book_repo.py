from app.models.domain import Book, Author, BookCopy
from app.extensions import db
from sqlalchemy.orm import joinedload


class BookRepository:
    @staticmethod
    def get_paginated(page, per_page):
        return (
            Book.query
            .options(joinedload(Book.authors), joinedload(Book.category), joinedload(Book.publisher))
            .paginate(page=page, per_page=per_page, error_out=False)
        )

    @staticmethod
    def get_by_id(book_id):
        return (
            Book.query
            .options(
                joinedload(Book.authors),
                joinedload(Book.category),
                joinedload(Book.publisher),
                joinedload(Book.copies),
            )
            .get(book_id)
        )

    @staticmethod
    def get_by_isbn(isbn):
        return Book.query.filter_by(isbn=isbn).first()

    @staticmethod
    def search(query, page, per_page):
        return (
            Book.query
            .options(joinedload(Book.authors), joinedload(Book.category), joinedload(Book.publisher))
            .filter(Book.title.ilike(f'%{query}%'))
            .paginate(page=page, per_page=per_page, error_out=False)
        )

    @staticmethod
    def create(book):
        db.session.add(book)
        db.session.flush()
        return book

    @staticmethod
    def delete(book):
        db.session.delete(book)
        db.session.commit()
