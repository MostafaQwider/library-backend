from app.repositories.author_repo import AuthorRepository
from app.models.domain import Author
from app.extensions import db


class AuthorService:
    @staticmethod
    def list_authors():
        return AuthorRepository.get_all()

    @staticmethod
    def get_author(author_id):
        author = AuthorRepository.get_by_id(author_id)
        if not author:
            raise ValueError("Author not found")
        return author

    @staticmethod
    def create_author(data):
        full_name = (data.get('full_name') or '').strip()
        if not full_name:
            raise ValueError("full_name is required")
        author = Author(full_name=full_name)
        AuthorRepository.create(author)
        db.session.commit()
        return author

    @staticmethod
    def update_author(author_id, data):
        author = AuthorRepository.get_by_id(author_id)
        if not author:
            raise ValueError("Author not found")
        full_name = (data.get('full_name') or '').strip()
        if not full_name:
            raise ValueError("full_name is required")
        author.full_name = full_name
        db.session.commit()
        return author

    @staticmethod
    def delete_author(author_id):
        author = AuthorRepository.get_by_id(author_id)
        if not author:
            raise ValueError("Author not found")
        AuthorRepository.delete(author)
        db.session.commit()
