from flask import Blueprint, request, jsonify
from app.services.book_copy_service import BookCopyService
from app.schemas import BookCopySchema

book_copies_bp = Blueprint('book_copies', __name__)
_schema = BookCopySchema()
_schema_many = BookCopySchema(many=True)


@book_copies_bp.route('', methods=['POST'])
def create_copy():
    try:
        data = request.get_json()
        copy = BookCopyService.create_copy(data)
        return jsonify({"success": True, "message": "Book copy created", "data": _schema.dump(copy)}), 201
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@book_copies_bp.route('/book/<int:book_id>', methods=['GET'])
def list_copies_by_book(book_id):
    try:
        copies = BookCopyService.list_by_book(book_id)
        return jsonify({"success": True, "message": "Copies fetched", "data": _schema_many.dump(copies)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404


@book_copies_bp.route('/<int:id>', methods=['PUT'])
def update_copy(id):
    try:
        data = request.get_json()
        copy = BookCopyService.update_copy(id, data)
        return jsonify({"success": True, "message": "Book copy updated", "data": _schema.dump(copy)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@book_copies_bp.route('/<int:id>', methods=['DELETE'])
def delete_copy(id):
    try:
        BookCopyService.delete_copy(id)
        return jsonify({"success": True, "message": "Book copy deleted", "data": {}})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404
