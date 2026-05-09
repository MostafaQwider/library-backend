from app.models.domain import Category
from app.extensions import db


class CategoryRepository:
    @staticmethod
    def get_all():
        return Category.query.order_by(Category.name).all()

    @staticmethod
    def get_by_id(category_id):
        return Category.query.get(category_id)

    @staticmethod
    def get_by_name(name):
        return Category.query.filter_by(name=name).first()

    @staticmethod
    def create(category):
        db.session.add(category)
        db.session.flush()
        return category

    @staticmethod
    def delete(category):
        db.session.delete(category)
