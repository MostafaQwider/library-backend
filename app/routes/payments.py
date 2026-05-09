from flask import Blueprint, request, jsonify
from app.services.payment_service import PaymentService
from app.routes.auth_middleware import token_required

payments_bp = Blueprint('payments', __name__)

@payments_bp.route('/deposit/confirm', methods=['POST'])
@token_required
def confirm_deposit(current_user_id, current_user_role):
    # Only librarians/admins should be able to confirm deposits
    if current_user_role not in ['LIBRARIAN', 'ADMIN']:
        return jsonify({"success": False, "message": "Unauthorized"}), 403
        
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        amount = data.get('amount')
        
        if not user_id or not amount:
            return jsonify({"success": False, "message": "user_id and amount are required"}), 400
            
        PaymentService.confirm_deposit(user_id, amount)
        return jsonify({"success": True, "message": "Deposit confirmed successfully"}), 200
        
    except ValueError as e:
        return jsonify({"success": False, "message": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "message": "An error occurred"}), 500
