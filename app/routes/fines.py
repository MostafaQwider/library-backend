from flask import Blueprint, request, jsonify
from app.services.fine_service import FineService
from app.schemas import FineSchema
from app.routes.auth_middleware import token_required

fines_bp = Blueprint('fines', __name__)

@fines_bp.route('', methods=['GET'])
@token_required
def get_fines(current_user_id, current_user_role):
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 100, type=int)
    paginated = FineService.get_fines(current_user_id, current_user_role, page, per_page)
    return jsonify({"success": True, "message": "Fines fetched", "data": {"items": FineSchema(many=True).dump(paginated.items), "total": paginated.total}})

@fines_bp.route('', methods=['POST'])
@token_required
def create_fine(current_user_id, current_user_role):
    if current_user_role not in ['ADMIN', 'STAFF']:
        return jsonify({"success": False, "message": "Unauthorized"}), 403
    
    data = request.json
    loan_id = data.get('loan_id')
    user_id = data.get('user_id')
    fine_type = data.get('fine_type')
    amount = data.get('amount')
    
    if not all([loan_id, user_id, fine_type, amount]):
        return jsonify({"success": False, "message": "Missing required fields"}), 400
        
    fine = FineService.create_fine(loan_id, user_id, fine_type, amount)
    return jsonify({"success": True, "message": "Fine created", "data": FineSchema().dump(fine)}), 201

@fines_bp.route('/<int:id>/pay', methods=['POST'])
@token_required
def pay_fine(current_user_id, current_user_role, id):
    try:
        fine = FineService.pay_fine(current_user_id, id, current_user_role)
        return jsonify({"success": True, "message": "Fine paid", "data": FineSchema().dump(fine)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400
