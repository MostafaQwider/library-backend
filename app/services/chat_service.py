from app.repositories.chat_repo import ChatRepository
from app.models.domain import ChatSession, ChatMessage

class ChatService:
    @staticmethod
    def create_session(user_id):
        session = ChatSession(user_id=user_id)
        return ChatRepository.create_session(session)

    @staticmethod
    def send_message(user_id, session_id, text):
        msg = ChatMessage(session_id=session_id, sender_id=user_id, message=text)
        return ChatRepository.create_message(msg)

    @staticmethod
    def get_messages(session_id, page=1, per_page=20):
        return ChatRepository.get_session_messages(session_id, page, per_page)
