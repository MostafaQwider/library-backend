from app.repositories.faq_repo import FaqRepository
from app.repositories.tag_repo import TagRepository
from app.models.domain import FaqKb
from app.extensions import db


class FaqService:
    @staticmethod
    def list_faqs():
        return FaqRepository.get_all()

    @staticmethod
    def get_faq(faq_id):
        faq = FaqRepository.get_by_id(faq_id)
        if not faq:
            raise ValueError("FAQ not found")
        return faq

    @staticmethod
    def create_faq(data):
        question = (data.get('question') or '').strip()
        answer = (data.get('answer') or '').strip()
        tag_ids = data.get('tag_ids', [])
        
        if not question or not answer:
            raise ValueError("Question and answer are required")
            
        faq = FaqKb(question=question, answer=answer)
        
        if tag_ids:
            for tid in tag_ids:
                tag = TagRepository.get_by_id(tid)
                if tag:
                    faq.tags.append(tag)
        
        FaqRepository.create(faq)
        db.session.commit()
        return faq

    @staticmethod
    def update_faq(faq_id, data):
        faq = FaqRepository.get_by_id(faq_id)
        if not faq:
            raise ValueError("FAQ not found")
            
        if 'question' in data:
            faq.question = data['question'].strip()
        if 'answer' in data:
            faq.answer = data['answer'].strip()
            
        if 'tag_ids' in data:
            faq.tags = []
            for tid in data['tag_ids']:
                tag = TagRepository.get_by_id(tid)
                if tag:
                    faq.tags.append(tag)
                    
        db.session.commit()
        return faq

    @staticmethod
    def delete_faq(faq_id):
        faq = FaqRepository.get_by_id(faq_id)
        if not faq:
            raise ValueError("FAQ not found")
        FaqRepository.delete(faq)
        db.session.commit()

    @staticmethod
    def search_faq_by_question(question):
        faq = FaqRepository.find_by_question(question)
        if not faq:
            raise ValueError("Answer not found for the given question")
        return faq.answer
