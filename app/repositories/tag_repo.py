from app.models.domain import Tag
from app.extensions import db


class TagRepository:
    @staticmethod
    def get_all():
        return Tag.query.order_by(Tag.name).all()

    @staticmethod
    def get_by_id(tag_id):
        return Tag.query.get(tag_id)

    @staticmethod
    def get_by_name(name):
        return Tag.query.filter_by(name=name).first()

    @staticmethod
    def create(tag):
        db.session.add(tag)
        db.session.flush()
        return tag

    @staticmethod
    def delete(tag):
        db.session.delete(tag)
