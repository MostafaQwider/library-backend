from app.models.domain import Notification

class NotificationRepository:
    @staticmethod
    def get_user_notifications(user_id, page, per_page):
        return Notification.query.filter_by(user_id=user_id).order_by(Notification.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
