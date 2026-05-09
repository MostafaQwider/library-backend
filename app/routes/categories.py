from flask import Blueprint, request, jsonify
from app.services.category_service import CategoryService
from app.schemas import CategorySchema

categories_bp = Blueprint('categories', __name__)
_schema = CategorySchema()
_schema_many = CategorySchema(many=True)


@categories_bp.route('', methods=['GET'])
def list_categories():
    categories = CategoryService.list_categories()
    return jsonify({"success": True, "message": "Categories fetched", "data": _schema_many.dump(categories)})


@categories_bp.route('/<int:id>', methods=['GET'])
def get_category(id):
    try:
        category = CategoryService.get_category(id)
        return jsonify({"success": True, "message": "Category fetched", "data": _schema.dump(category)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404


@categories_bp.route('', methods=['POST'])
def create_category():
    try:
        data = request.get_json()
        category = CategoryService.create_category(data)
        return jsonify({"success": True, "message": "Category created", "data": _schema.dump(category)}), 201
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@categories_bp.route('/<int:id>', methods=['PUT'])
def update_category(id):
    try:
        data = request.get_json()
        category = CategoryService.update_category(id, data)
        return jsonify({"success": True, "message": "Category updated", "data": _schema.dump(category)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@categories_bp.route('/<int:id>', methods=['DELETE'])
def delete_category(id):
    try:
        CategoryService.delete_category(id)
        return jsonify({"success": True, "message": "Category deleted", "data": {}})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404
