from app.repositories.user_repo import UserRepository
from app.models.domain import User, Role, LoanPolicy
from app.extensions import bcrypt, db
import jwt
from flask import current_app
from datetime import datetime, timedelta

class UserService:
    @staticmethod
    def register(data):
        if not data.get('university_number') or not str(data.get('university_number')).strip():
            raise ValueError("university_number is required")

        if UserRepository.get_by_university_number(data['university_number']):
            raise ValueError("University number already in use")

        if UserRepository.get_by_email(data['email']):
            raise ValueError("Email already in use")
        
        role_name = data.get('role', 'STUDENT')
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            raise ValueError(f"Role {role_name} not found")

        hashed = bcrypt.generate_password_hash(data['password']).decode('utf-8')
        user = User(
            university_number=data['university_number'],
            email=data['email'],
            phone=data.get('phone'),
            password=hashed,
            full_name=data['full_name'],
            role_id=role.id
        )
        user = UserRepository.create(user)
        
        # Automatically create a record in user_deposits
        from app.repositories.user_deposit_repo import UserDepositRepository
        policy = LoanPolicy.query.first()
        deposit_amount = policy.deposit_amount if policy else 500.00
        currency = 'SYP'  # Default currency as LoanPolicy doesn't have it
        
        UserDepositRepository.create(user.id, deposit_amount, currency, 'NOT_PAID')
        db.session.commit()
        
        token = jwt.encode({
            'user_id': user.id,
            'role': user.role.name if user.role else role_name,
            'exp': datetime.utcnow() + timedelta(days=1)
        }, current_app.config['SECRET_KEY'], algorithm='HS256')
        
        return token, user

    @staticmethod
    def get_profile(user_id):
        user = UserRepository.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
            
        # Ensure deposit info is always present
        if not user.deposit:
            from app.repositories.user_deposit_repo import UserDepositRepository
            policy = LoanPolicy.query.first()
            deposit_amount = policy.deposit_amount if policy else 500.00
            currency = 'SYP'
            UserDepositRepository.create(user.id, deposit_amount, currency, 'NOT_PAID')
            db.session.commit()
            
        return user

    @staticmethod
    def login(email, password):
        user = UserRepository.get_by_email(email)
        if not user or not bcrypt.check_password_hash(user.password, password):
            raise ValueError("Invalid credentials")

        token = jwt.encode({
            'user_id': user.id,
            'role': user.role.name if user.role else 'STUDENT',
            'exp': datetime.utcnow() + timedelta(days=1)
        }, current_app.config['SECRET_KEY'], algorithm='HS256')
        
        return token, user

    @staticmethod
    def list_users(page, per_page):
        return UserRepository.get_all_paginated(page, per_page)

    @staticmethod
    def update_interests(user_id, tag_ids):
        user = UserRepository.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
            
        from app.repositories.tag_repo import TagRepository
        user.interests = []
        for tid in tag_ids:
            tag = TagRepository.get_by_id(tid)
            if tag:
                user.interests.append(tag)
        
        db.session.commit()
        return user
