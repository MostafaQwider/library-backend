from flask import Blueprint, request, jsonify
from app.services.loan_policy_service import LoanPolicyService
from app.schemas import LoanPolicySchema

policies_bp = Blueprint('policies', __name__)
_schema = LoanPolicySchema()


@policies_bp.route('', methods=['GET'])
def get_policy():
    policy = LoanPolicyService.get_policy()
    return jsonify({"success": True, "message": "Policy fetched", "data": _schema.dump(policy)})


@policies_bp.route('', methods=['PUT'])
def update_policy():
    try:
        data = request.get_json()
        policy = LoanPolicyService.update_policy(data)
        return jsonify({"success": True, "message": "Policy updated", "data": _schema.dump(policy)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400
