from flask import Blueprint, request, jsonify
from app.services.faq_service import FaqService
from app.schemas import FaqSchema

faq_bp = Blueprint('faq', __name__)
_schema = FaqSchema()
_schema_many = FaqSchema(many=True)


@faq_bp.route('', methods=['GET'])
def list_faqs():
    faqs = FaqService.list_faqs()
    return jsonify({"success": True, "message": "FAQs fetched", "data": _schema_many.dump(faqs)})


@faq_bp.route('/<int:id>', methods=['GET'])
def get_faq(id):
    try:
        faq = FaqService.get_faq(id)
        return jsonify({"success": True, "message": "FAQ fetched", "data": _schema.dump(faq)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404


@faq_bp.route('', methods=['POST'])
def create_faq():
    try:
        data = request.get_json()
        faq = FaqService.create_faq(data)
        return jsonify({"success": True, "message": "FAQ created", "data": _schema.dump(faq)}), 201
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@faq_bp.route('/<int:id>', methods=['PUT'])
def update_faq(id):
    try:
        data = request.get_json()
        faq = FaqService.update_faq(id, data)
        return jsonify({"success": True, "message": "FAQ updated", "data": _schema.dump(faq)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400


@faq_bp.route('/<int:id>', methods=['DELETE'])
def delete_faq(id):
    try:
        FaqService.delete_faq(id)
        return jsonify({"success": True, "message": "FAQ deleted", "data": {}})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404

@faq_bp.route('/search', methods=['GET'])
def search_faq():
    question = request.args.get('question')
    if not question:
        return jsonify({"success": False, "message": "Question parameter is required", "data": {}}), 400
        
    try:
        answer = FaqService.search_faq_by_question(question)
        return jsonify({"success": True, "message": "Answer found", "data": {"answer": answer}})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404
