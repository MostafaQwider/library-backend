from app.repositories.publisher_repo import PublisherRepository
from app.models.domain import Publisher
from app.extensions import db


class PublisherService:
    @staticmethod
    def list_publishers():
        return PublisherRepository.get_all()

    @staticmethod
    def get_publisher(publisher_id):
        publisher = PublisherRepository.get_by_id(publisher_id)
        if not publisher:
            raise ValueError("Publisher not found")
        return publisher

    @staticmethod
    def create_publisher(data):
        name = (data.get('name') or '').strip()
        if not name:
            raise ValueError("name is required")
        if PublisherRepository.get_by_name(name):
            raise ValueError("Publisher name already exists")
        publisher = Publisher(name=name)
        PublisherRepository.create(publisher)
        db.session.commit()
        return publisher

    @staticmethod
    def update_publisher(publisher_id, data):
        publisher = PublisherRepository.get_by_id(publisher_id)
        if not publisher:
            raise ValueError("Publisher not found")
        name = (data.get('name') or '').strip()
        if not name:
            raise ValueError("name is required")
        existing = PublisherRepository.get_by_name(name)
        if existing and existing.id != publisher_id:
            raise ValueError("Publisher name already exists")
        publisher.name = name
        db.session.commit()
        return publisher

    @staticmethod
    def delete_publisher(publisher_id):
        publisher = PublisherRepository.get_by_id(publisher_id)
        if not publisher:
            raise ValueError("Publisher not found")
        PublisherRepository.delete(publisher)
        db.session.commit()
