from flask import Blueprint, request, jsonify
from app.services.loan_service import LoanService
from app.schemas import LoanSchema
from app.routes.auth_middleware import token_required

loans_bp = Blueprint('loans', __name__)

@loans_bp.route('/borrow', methods=['POST'])
@token_required
def borrow_book(current_user_id, current_user_role):
    try:
        data = request.get_json()
        target_user_id = current_user_id
        
        # If admin, allow borrowing for another user
        if current_user_role in ['ADMIN', 'LIBRARIAN', 'STAFF'] and 'user_id' in data:
            target_user_id = data['user_id']
            
        loan = LoanService.borrow_book(target_user_id, data['book_id'])
        return jsonify({"success": True, "message": "Book borrowed", "data": LoanSchema().dump(loan)}), 201
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400

@loans_bp.route('/<int:id>/return', methods=['POST'])
@token_required
def return_book(current_user_id, current_user_role, id):
    try:
        loan = LoanService.return_book(current_user_id, id, current_user_role)
        return jsonify({"success": True, "message": "Book returned", "data": LoanSchema().dump(loan)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400

@loans_bp.route('', methods=['GET'])
@token_required
def my_loans(current_user_id, current_user_role):
    page = request.args.get('page', 1, type=int)
    if current_user_role in ['ADMIN', 'LIBRARIAN']:
        paginated = LoanService.get_all_loans(page)
        schema = LoanSchema(many=True)
    else:
        paginated = LoanService.get_user_loans(current_user_id, page)
        schema = LoanSchema(many=True, exclude=('user',))
        
    return jsonify({"success": True, "message": "Loans fetched", "data": {"items": schema.dump(paginated.items), "total": paginated.total}})
