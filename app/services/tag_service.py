from app.repositories.tag_repo import TagRepository
from app.models.domain import Tag
from app.extensions import db


class TagService:
    @staticmethod
    def list_tags():
        return TagRepository.get_all()

    @staticmethod
    def get_tag(tag_id):
        tag = TagRepository.get_by_id(tag_id)
        if not tag:
            raise ValueError("Tag not found")
        return tag

    @staticmethod
    def create_tag(data):
        name = (data.get('name') or '').strip()
        if not name:
            raise ValueError("Tag name is required")
        
        if TagRepository.get_by_name(name):
            raise ValueError("Tag already exists")
            
        tag = Tag(name=name)
        TagRepository.create(tag)
        db.session.commit()
        return tag

    @staticmethod
    def update_tag(tag_id, data):
        tag = TagRepository.get_by_id(tag_id)
        if not tag:
            raise ValueError("Tag not found")
            
        name = (data.get('name') or '').strip()
        if not name:
            raise ValueError("Tag name is required")
            
        existing = TagRepository.get_by_name(name)
        if existing and existing.id != tag_id:
            raise ValueError("Tag name already exists")
            
        tag.name = name
        db.session.commit()
        return tag

    @staticmethod
    def delete_tag(tag_id):
        tag = TagRepository.get_by_id(tag_id)
        if not tag:
            raise ValueError("Tag not found")
        TagRepository.delete(tag)
        db.session.commit()
