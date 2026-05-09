from app.repositories.category_repo import CategoryRepository
from app.models.domain import Category
from app.extensions import db


class CategoryService:
    @staticmethod
    def list_categories():
        return CategoryRepository.get_all()

    @staticmethod
    def get_category(category_id):
        category = CategoryRepository.get_by_id(category_id)
        if not category:
            raise ValueError("Category not found")
        return category

    @staticmethod
    def create_category(data):
        name = (data.get('name') or '').strip()
        if not name:
            raise ValueError("name is required")
        if CategoryRepository.get_by_name(name):
            raise ValueError("Category name already exists")
        category = Category(name=name)
        CategoryRepository.create(category)
        db.session.commit()
        return category

    @staticmethod
    def update_category(category_id, data):
        category = CategoryRepository.get_by_id(category_id)
        if not category:
            raise ValueError("Category not found")
        name = (data.get('name') or '').strip()
        if not name:
            raise ValueError("name is required")
        existing = CategoryRepository.get_by_name(name)
        if existing and existing.id != category_id:
            raise ValueError("Category name already exists")
        category.name = name
        db.session.commit()
        return category

    @staticmethod
    def delete_category(category_id):
        category = CategoryRepository.get_by_id(category_id)
        if not category:
            raise ValueError("Category not found")
        CategoryRepository.delete(category)
        db.session.commit()
