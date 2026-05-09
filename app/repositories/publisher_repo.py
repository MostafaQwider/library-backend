from app.models.domain import Publisher
from app.extensions import db


class PublisherRepository:
    @staticmethod
    def get_all():
        return Publisher.query.order_by(Publisher.name).all()

    @staticmethod
    def get_by_id(publisher_id):
        return Publisher.query.get(publisher_id)

    @staticmethod
    def get_by_name(name):
        return Publisher.query.filter_by(name=name).first()

    @staticmethod
    def create(publisher):
        db.session.add(publisher)
        db.session.flush()
        return publisher

    @staticmethod
    def delete(publisher):
        db.session.delete(publisher)
