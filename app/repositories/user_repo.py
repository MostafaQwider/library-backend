from app.models.domain import User
from app.extensions import db
from sqlalchemy.orm import joinedload

class UserRepository:
    @staticmethod
    def get_by_email(email):
        return User.query.options(joinedload(User.role)).filter_by(email=email).first()
        
    @staticmethod
    def get_by_university_number(university_number):
        return User.query.options(joinedload(User.role)).filter_by(university_number=university_number).first()
        
    @staticmethod
    def get_by_id(user_id):
        return User.query.options(joinedload(User.role)).get(user_id)

    @staticmethod
    def create(user):
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def get_all_paginated(page, per_page):
        return User.query.options(joinedload(User.role)).paginate(page=page, per_page=per_page, error_out=False)
