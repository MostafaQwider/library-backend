from app.models.domain import ChatSession, ChatMessage
from app.extensions import db

class ChatRepository:
    @staticmethod
    def create_session(session):
        db.session.add(session)
        db.session.commit()
        return session

    @staticmethod
    def create_message(message):
        db.session.add(message)
        db.session.commit()
        return message

    @staticmethod
    def get_session_messages(session_id, page, per_page):
        return ChatMessage.query.filter_by(session_id=session_id).order_by(ChatMessage.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
