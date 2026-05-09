from flask import Blueprint, request, jsonify
from app.services.recommendation_service import RecommendationService
from app.schemas import RecommendationSchema

recommendations_bp = Blueprint('recommendations', __name__)
_schema = RecommendationSchema()
_schema_many = RecommendationSchema(many=True)


@recommendations_bp.route('', methods=['GET'])
def list_recommendations():
    recs = RecommendationService.list_recommendations()
    return jsonify({"success": True, "message": "Recommendations fetched", "data": _schema_many.dump(recs)})


@recommendations_bp.route('/user/<int:user_id>', methods=['GET'])
def get_user_recommendations(user_id):
    recs = RecommendationService.get_user_recommendations(user_id)
    return jsonify({"success": True, "message": "User recommendations fetched", "data": _schema_many.dump(recs)})


@recommendations_bp.route('', methods=['POST'])
def create_recommendation():
    try:
        data = request.get_json()
        rec = RecommendationService.create_recommendation(data)
        return jsonify({"success": True, "message": "Recommendation created", "data": _schema.dump(rec)}), 201
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@recommendations_bp.route('/<int:id>', methods=['DELETE'])
def delete_recommendation(id):
    try:
        RecommendationService.delete_recommendation(id)
        return jsonify({"success": True, "message": "Recommendation deleted", "data": {}})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404
