from flask import Blueprint, request, jsonify
from app.services.tag_service import TagService
from app.schemas import TagSchema

tags_bp = Blueprint('tags', __name__)
_schema = TagSchema()
_schema_many = TagSchema(many=True)


@tags_bp.route('', methods=['GET'])
def list_tags():
    tags = TagService.list_tags()
    return jsonify({"success": True, "message": "Tags fetched", "data": _schema_many.dump(tags)})


@tags_bp.route('/<int:id>', methods=['GET'])
def get_tag(id):
    try:
        tag = TagService.get_tag(id)
        return jsonify({"success": True, "message": "Tag fetched", "data": _schema.dump(tag)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404


@tags_bp.route('', methods=['POST'])
def create_tag():
    try:
        data = request.get_json()
        tag = TagService.create_tag(data)
        return jsonify({"success": True, "message": "Tag created", "data": _schema.dump(tag)}), 201
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@tags_bp.route('/<int:id>', methods=['PUT'])
def update_tag(id):
    try:
        data = request.get_json()
        tag = TagService.update_tag(id, data)
        return jsonify({"success": True, "message": "Tag updated", "data": _schema.dump(tag)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@tags_bp.route('/<int:id>', methods=['DELETE'])
def delete_tag(id):
    try:
        TagService.delete_tag(id)
        return jsonify({"success": True, "message": "Tag deleted", "data": {}})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404
