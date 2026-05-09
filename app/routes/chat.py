from flask import Blueprint, request, jsonify
from app.services.chat_service import ChatService
from app.schemas import ChatSessionSchema, ChatMessageSchema
from app.routes.auth_middleware import token_required

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/sessions', methods=['POST'])
@token_required
def create_session(current_user_id, current_user_role):
    session = ChatService.create_session(current_user_id)
    return jsonify({"success": True, "message": "Session created", "data": ChatSessionSchema().dump(session)}), 201

@chat_bp.route('/sessions/<int:session_id>/messages', methods=['POST'])
@token_required
def send_message(current_user_id, current_user_role, session_id):
    data = request.get_json()
    msg = ChatService.send_message(current_user_id, session_id, data['message'])
    return jsonify({"success": True, "message": "Message sent", "data": ChatMessageSchema().dump(msg)}), 201

@chat_bp.route('/sessions/<int:session_id>/messages', methods=['GET'])
@token_required
def get_messages(current_user_id, current_user_role, session_id):
    page = request.args.get('page', 1, type=int)
    paginated = ChatService.get_messages(session_id, page)
    return jsonify({"success": True, "message": "Messages fetched", "data": {"items": ChatMessageSchema(many=True).dump(paginated.items), "total": paginated.total}})
