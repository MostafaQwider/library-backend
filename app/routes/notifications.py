from flask import Blueprint, request, jsonify
from app.services.notification_service import NotificationService
from app.schemas import NotificationSchema
from app.routes.auth_middleware import token_required

notifications_bp = Blueprint('notifications', __name__)

@notifications_bp.route('', methods=['GET'])
@token_required
def my_notifications(current_user_id, current_user_role):
    page = request.args.get('page', 1, type=int)
    paginated = NotificationService.get_user_notifications(current_user_id, page)
    return jsonify({"success": True, "message": "Notifications fetched", "data": {"items": NotificationSchema(many=True).dump(paginated.items), "total": paginated.total}})
