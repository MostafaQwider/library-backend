import uuid
from app.repositories.book_repo import BookRepository
from app.repositories.author_repo import AuthorRepository
from app.repositories.book_copy_repo import BookCopyRepository
from app.repositories.location_repo import LocationRepository
from app.models.domain import Book, Author, BookCopy
from app.extensions import db


class BookService:
    @staticmethod
    def list_books(page=1, per_page=10):
        return BookRepository.get_paginated(page, per_page)

    @staticmethod
    def get_book(book_id):
        book = BookRepository.get_by_id(book_id)
        if not book:
            raise ValueError("Book not found")
        return book

    @staticmethod
    def search_books(query, page=1, per_page=10):
        return BookRepository.search(query, page, per_page)

    @staticmethod
    def delete_book(book_id):
        book = BookRepository.get_by_id(book_id)
        if not book:
            raise ValueError("Book not found")
        return BookRepository.delete(book)

    @staticmethod
    def update_book(book_id, data):
        """Update full book fields, including copies and authors if provided."""
        book = BookRepository.get_by_id(book_id)
        if not book:
            raise ValueError("Book not found")

        # Check ISBN uniqueness if changed
        new_isbn = data.get('isbn')
        if new_isbn and new_isbn != book.isbn:
            existing = BookRepository.get_by_isbn(new_isbn)
            if existing and existing.id != book_id:
                raise ValueError("A book with this ISBN already exists")

        # Update allowed fields
        updatable_fields = [
            'title', 'isbn', 'summary', 'description',
            'language', 'publish_year', 'publisher_id',
            'category_id', 'cover_image_url'
        ]
        for field in updatable_fields:
            if field in data:
                setattr(book, field, data[field])

        # Handle authors if present
        if 'authors' in data:
            book.authors = []  # Clear existing authors
            BookService._handle_authors(book, data['authors'])

        try:
            # Handle copies if present
            if 'copies' in data:
                incoming_copies = data['copies']
                incoming_copy_ids = [c['id'] for c in incoming_copies if c.get('id')]

                # 1. Delete removed copies
                for copy in list(book.copies):
                    if copy.id not in incoming_copy_ids:
                        db.session.delete(copy)

                # 2. Update existing / add new
                for copy_data in incoming_copies:
                    if copy_data.get('id'):
                        # Update existing
                        copy = next((c for c in book.copies if c.id == copy_data['id']), None)
                        if copy:
                            copy_code = (copy_data.get('copy_code') or '').strip()
                            barcode_value = (copy_data.get('barcode_value') or '').strip()

                            # check unique constraints for copy_code and barcode_value
                            if copy_code and copy_code != copy.copy_code:
                                existing_copy = BookCopyRepository.get_by_copy_code(copy_code)
                                if existing_copy and existing_copy.id != copy.id:
                                    raise ValueError(f"copy_code '{copy_code}' already exists")
                                copy.copy_code = copy_code

                            if barcode_value and barcode_value != copy.barcode_value:
                                existing_copy = BookCopyRepository.get_by_barcode(barcode_value)
                                if existing_copy and existing_copy.id != copy.id:
                                    raise ValueError(f"barcode_value '{barcode_value}' already exists")
                                copy.barcode_value = barcode_value

                            if 'status' in copy_data:
                                copy.status = copy_data['status']
                            if 'location_id' in copy_data:
                                location_id = copy_data['location_id']
                                if location_id and not LocationRepository.get_by_id(location_id):
                                    raise ValueError(f"Location with id {location_id} not found")
                                copy.location_id = location_id
                            if 'acquired_at' in copy_data:
                                copy.acquired_at = copy_data['acquired_at']
                    else:
                        # Add new
                        BookService._build_copy(book.id, copy_data)

            db.session.commit()
            return book
        except Exception:
            db.session.rollback()
            raise

    # ------------------------------------------------
    # POST /books/full  —  transactional full creation
    # ------------------------------------------------
    @staticmethod
    def create_full_book(data):
        try:
            book = BookService._create_book(data)
            BookService._handle_authors(book, data.get('authors', []))
            BookService._create_copies(book, data)
            db.session.commit()
            return book
        except Exception:
            db.session.rollback()
            raise

    # -------- internal helpers --------

    @staticmethod
    def _create_book(data):
        title = (data.get('title') or '').strip()
        if not title:
            raise ValueError("title is required")

        isbn = data.get('isbn')
        if isbn and BookRepository.get_by_isbn(isbn):
            raise ValueError("A book with this ISBN already exists")

        book = Book(
            title=title,
            isbn=isbn,
            summary=data.get('summary'),
            description=data.get('description'),
            language=data.get('language'),
            publish_year=data.get('publish_year'),
            publisher_id=data.get('publisher_id'),
            category_id=data.get('category_id'),
            cover_image_url=data.get('cover_image_url'),
        )
        return BookRepository.create(book)

    @staticmethod
    def _handle_authors(book, authors_data):
        """
        Each item is either {"id": x} → use existing author
                         or {"name": "..."} → create if not found
        """
        for entry in authors_data:
            author_id = entry.get('id')
            author_name = (entry.get('name') or '').strip()

            if author_id:
                author = AuthorRepository.get_by_id(author_id)
                if not author:
                    raise ValueError(f"Author with id {author_id} not found")
            elif author_name:
                author = AuthorRepository.get_by_name(author_name)
                if not author:
                    author = Author(full_name=author_name)
                    AuthorRepository.create(author)
            else:
                raise ValueError("Each author entry must have 'id' or 'name'")

            if author not in book.authors:
                book.authors.append(author)

    @staticmethod
    def _create_copies(book, data):
        """
        Option 1: explicit list of copies
        Option 2: copies_count + default_location_id  → auto-generate
        """
        copies_data = data.get('copies')
        copies_count = data.get('copies_count')

        if copies_data is not None:
            for copy_data in copies_data:
                BookService._build_copy(book.id, copy_data)
        elif copies_count is not None:
            default_location_id = data.get('default_location_id')
            if default_location_id and not LocationRepository.get_by_id(default_location_id):
                raise ValueError("default_location_id not found")
            for _ in range(int(copies_count)):
                BookService._build_copy(book.id, {
                    'location_id': default_location_id,
                })

    @staticmethod
    def _build_copy(book_id, copy_data):
        copy_code = (copy_data.get('copy_code') or '').strip() or f"CC-{uuid.uuid4().hex[:8].upper()}"
        barcode_value = (copy_data.get('barcode_value') or '').strip() or str(uuid.uuid4().hex)

        if BookCopyRepository.get_by_copy_code(copy_code):
            raise ValueError(f"copy_code '{copy_code}' already exists")
        if BookCopyRepository.get_by_barcode(barcode_value):
            raise ValueError(f"barcode_value '{barcode_value}' already exists")

        location_id = copy_data.get('location_id')
        if location_id and not LocationRepository.get_by_id(location_id):
            raise ValueError(f"Location with id {location_id} not found")

        copy = BookCopy(
            book_id=book_id,
            copy_code=copy_code,
            barcode_value=barcode_value,
            status=copy_data.get('status', 'AVAILABLE'),
            location_id=location_id,
            acquired_at=copy_data.get('acquired_at'),
        )
        BookCopyRepository.create(copy)
        return copy
