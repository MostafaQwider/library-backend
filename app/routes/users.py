from flask import Blueprint, request, jsonify
from app.services.user_service import UserService
from app.schemas import UserSchema
from app.routes.auth_middleware import token_required

users_bp = Blueprint('users', __name__)

@users_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        token, user = UserService.register(data)
        return jsonify({"success": True, "message": "User registered", "data": {"token": token, "user": UserSchema().dump(user)}}), 201
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400

@users_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        token, user = UserService.login(data['email'], data['password'])
        return jsonify({"success": True, "message": "Login successful", "data": {"token": token, "user": UserSchema().dump(user)}})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 401

@users_bp.route('/profile', methods=['GET', 'PUT'])
@token_required
def profile(current_user_id, current_user_role):
    from app.extensions import db
    from app.extensions import bcrypt
    
    if request.method == 'PUT':
        user = UserService.get_profile(current_user_id)
        data = request.get_json()
        if 'full_name' in data:
            user.full_name = data['full_name']
        if 'password' in data and data['password']:
            user.password = bcrypt.generate_password_hash(data['password']).decode('utf-8')
        
        db.session.commit()
        return jsonify({"success": True, "message": "Profile updated", "data": UserSchema().dump(user)})

    user = UserService.get_profile(current_user_id)
    return jsonify({"success": True, "message": "Profile fetched", "data": UserSchema().dump(user)})

@users_bp.route('', methods=['GET'])
@token_required
def list_users(current_user_id, current_user_role):
    if current_user_role not in ['LIBRARIAN', 'ADMIN']:
        return jsonify({"success": False, "message": "Unauthorized"}), 403
        
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    paginated = UserService.list_users(page, per_page)
    return jsonify({
        "success": True, 
        "message": "Users fetched", 
        "data": {
            "items": UserSchema(many=True).dump(paginated.items),
            "total": paginated.total,
            "page": paginated.page,
            "pages": paginated.pages
        }
    })


@users_bp.route('/interests', methods=['PUT'])
@token_required
def update_interests(current_user_id, current_user_role):
    try:
        data = request.get_json()
        tag_ids = data.get('tag_ids', [])
        user = UserService.update_interests(current_user_id, tag_ids)
        return jsonify({"success": True, "message": "Interests updated", "data": UserSchema().dump(user)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400
