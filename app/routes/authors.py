from flask import Blueprint, request, jsonify
from app.services.author_service import AuthorService
from app.schemas import AuthorSchema

authors_bp = Blueprint('authors', __name__)
_schema = AuthorSchema()
_schema_many = AuthorSchema(many=True)


@authors_bp.route('', methods=['GET'])
def list_authors():
    authors = AuthorService.list_authors()
    return jsonify({"success": True, "message": "Authors fetched", "data": _schema_many.dump(authors)})


@authors_bp.route('/<int:id>', methods=['GET'])
def get_author(id):
    try:
        author = AuthorService.get_author(id)
        return jsonify({"success": True, "message": "Author fetched", "data": _schema.dump(author)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404


@authors_bp.route('', methods=['POST'])
def create_author():
    try:
        data = request.get_json()
        author = AuthorService.create_author(data)
        return jsonify({"success": True, "message": "Author created", "data": _schema.dump(author)}), 201
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@authors_bp.route('/<int:id>', methods=['PUT'])
def update_author(id):
    try:
        data = request.get_json()
        author = AuthorService.update_author(id, data)
        return jsonify({"success": True, "message": "Author updated", "data": _schema.dump(author)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@authors_bp.route('/<int:id>', methods=['DELETE'])
def delete_author(id):
    try:
        AuthorService.delete_author(id)
        return jsonify({"success": True, "message": "Author deleted", "data": {}})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404
