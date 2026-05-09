from app.repositories.book_copy_repo import BookCopyRepository
from app.repositories.book_repo import BookRepository
from app.repositories.location_repo import LocationRepository
from app.models.domain import BookCopy
from app.extensions import db


class BookCopyService:
    @staticmethod
    def list_by_book(book_id):
        book = BookRepository.get_by_id(book_id)
        if not book:
            raise ValueError("Book not found")
        return BookCopyRepository.get_by_book_id(book_id)

    @staticmethod
    def create_copy(data):
        book_id = data.get('book_id')
        if not book_id:
            raise ValueError("book_id is required")
        if not BookRepository.get_by_id(book_id):
            raise ValueError("Book not found")

        copy_code = (data.get('copy_code') or '').strip() or None
        barcode_value = (data.get('barcode_value') or '').strip() or None

        if copy_code and BookCopyRepository.get_by_copy_code(copy_code):
            raise ValueError("copy_code already exists")
        if barcode_value and BookCopyRepository.get_by_barcode(barcode_value):
            raise ValueError("barcode_value already exists")

        location_id = data.get('location_id')
        if location_id and not LocationRepository.get_by_id(location_id):
            raise ValueError("Location not found")

        copy = BookCopy(
            book_id=book_id,
            copy_code=copy_code,
            barcode_value=barcode_value,
            status=data.get('status', 'AVAILABLE'),
            location_id=location_id,
            acquired_at=data.get('acquired_at'),
        )
        BookCopyRepository.create(copy)
        db.session.commit()
        return copy

    @staticmethod
    def update_copy(copy_id, data):
        copy = BookCopyRepository.get_by_id(copy_id)
        if not copy:
            raise ValueError("Book copy not found")

        if 'status' in data:
            valid_statuses = {'AVAILABLE', 'BORROWED', 'LOST', 'DAMAGED', 'MAINTENANCE'}
            if data['status'] not in valid_statuses:
                raise ValueError(f"status must be one of: {', '.join(valid_statuses)}")
            copy.status = data['status']

        if 'location_id' in data:
            location_id = data['location_id']
            if location_id and not LocationRepository.get_by_id(location_id):
                raise ValueError("Location not found")
            copy.location_id = location_id

        if 'copy_code' in data:
            copy_code = (data.get('copy_code') or '').strip() or None
            if copy_code and copy_code != copy.copy_code:
                if BookCopyRepository.get_by_copy_code(copy_code):
                    raise ValueError("copy_code already exists")
            copy.copy_code = copy_code

        if 'barcode_value' in data:
            barcode_value = (data.get('barcode_value') or '').strip() or None
            if barcode_value and barcode_value != copy.barcode_value:
                if BookCopyRepository.get_by_barcode(barcode_value):
                    raise ValueError("barcode_value already exists")
            copy.barcode_value = barcode_value

        db.session.commit()
        return copy

    @staticmethod
    def delete_copy(copy_id):
        copy = BookCopyRepository.get_by_id(copy_id)
        if not copy:
            raise ValueError("Book copy not found")
        BookCopyRepository.delete(copy)
        db.session.commit()
