from app.repositories.notification_repo import NotificationRepository

class NotificationService:
    @staticmethod
    def get_user_notifications(user_id, page=1, per_page=10):
        return NotificationRepository.get_user_notifications(user_id, page, per_page)
