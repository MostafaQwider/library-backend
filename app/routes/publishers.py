from flask import Blueprint, request, jsonify
from app.services.publisher_service import PublisherService
from app.schemas import PublisherSchema

publishers_bp = Blueprint('publishers', __name__)
_schema = PublisherSchema()
_schema_many = PublisherSchema(many=True)


@publishers_bp.route('', methods=['GET'])
def list_publishers():
    publishers = PublisherService.list_publishers()
    return jsonify({"success": True, "message": "Publishers fetched", "data": _schema_many.dump(publishers)})


@publishers_bp.route('/<int:id>', methods=['GET'])
def get_publisher(id):
    try:
        publisher = PublisherService.get_publisher(id)
        return jsonify({"success": True, "message": "Publisher fetched", "data": _schema.dump(publisher)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404


@publishers_bp.route('', methods=['POST'])
def create_publisher():
    try:
        data = request.get_json()
        publisher = PublisherService.create_publisher(data)
        return jsonify({"success": True, "message": "Publisher created", "data": _schema.dump(publisher)}), 201
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@publishers_bp.route('/<int:id>', methods=['PUT'])
def update_publisher(id):
    try:
        data = request.get_json()
        publisher = PublisherService.update_publisher(id, data)
        return jsonify({"success": True, "message": "Publisher updated", "data": _schema.dump(publisher)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@publishers_bp.route('/<int:id>', methods=['DELETE'])
def delete_publisher(id):
    try:
        PublisherService.delete_publisher(id)
        return jsonify({"success": True, "message": "Publisher deleted", "data": {}})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404
