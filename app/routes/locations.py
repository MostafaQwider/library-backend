from flask import Blueprint, request, jsonify
from app.services.location_service import LocationService
from app.schemas import LocationSchema

locations_bp = Blueprint('locations', __name__)
_schema = LocationSchema()
_schema_many = LocationSchema(many=True)


@locations_bp.route('', methods=['GET'])
def list_locations():
    locations = LocationService.list_locations()
    return jsonify({"success": True, "message": "Locations fetched", "data": _schema_many.dump(locations)})


@locations_bp.route('/<int:id>', methods=['GET'])
def get_location(id):
    try:
        location = LocationService.get_location(id)
        return jsonify({"success": True, "message": "Location fetched", "data": _schema.dump(location)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404


@locations_bp.route('', methods=['POST'])
def create_location():
    try:
        data = request.get_json()
        location = LocationService.create_location(data)
        return jsonify({"success": True, "message": "Location created", "data": _schema.dump(location)}), 201
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@locations_bp.route('/<int:id>', methods=['PUT'])
def update_location(id):
    try:
        data = request.get_json()
        location = LocationService.update_location(id, data)
        return jsonify({"success": True, "message": "Location updated", "data": _schema.dump(location)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@locations_bp.route('/<int:id>', methods=['DELETE'])
def delete_location(id):
    try:
        LocationService.delete_location(id)
        return jsonify({"success": True, "message": "Location deleted", "data": {}})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404
