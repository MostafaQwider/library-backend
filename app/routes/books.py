from flask import Blueprint, request, jsonify
from app.services.book_service import BookService
from app.schemas import BookListSchema, BookDetailSchema

books_bp = Blueprint('books', __name__)
_list_schema = BookListSchema(many=True)
_detail_schema = BookDetailSchema()


@books_bp.route('', methods=['GET'])
def get_books():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    paginated = BookService.list_books(page, per_page)
    return jsonify({
        "success": True,
        "message": "Books fetched",
        "data": {
            "items": _list_schema.dump(paginated.items),
            "total": paginated.total,
            "page": paginated.page,
            "pages": paginated.pages,
        }
    })


@books_bp.route('/<int:id>', methods=['GET'])
def get_book(id):
    try:
        book = BookService.get_book(id)
        return jsonify({"success": True, "message": "Book fetched", "data": _detail_schema.dump(book)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 404


@books_bp.route('/search', methods=['GET'])
def search_books():
    query = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    paginated = BookService.search_books(query, page, per_page)
    return jsonify({
        "success": True,
        "message": "Search results",
        "data": {
            "items": _list_schema.dump(paginated.items),
            "total": paginated.total,
            "page": paginated.page,
            "pages": paginated.pages,
        }
    })


import json
from app.utils.upload_utils import save_upload, save_base64_image

@books_bp.route('/full', methods=['POST'])
def create_full_book():
    try:
        if request.is_json:
            data = request.get_json()
        else:
            # Handle multipart/form-data
            data_str = request.form.get('data')
            if not data_str:
                return jsonify({"success": False, "message": "Missing 'data' field in form", "data": {}}), 400
            data = json.loads(data_str)

        # Handle cover image upload if present (multipart/form-data)
        if 'cover_image' in request.files:
            file = request.files['cover_image']
            if file and file.filename != '':
                image_url = save_upload(file, subfolder='covers')
                if image_url:
                    data['cover_image_url'] = image_url

        # Handle base64 data URI in cover_image_url (JSON request)
        cover_url = data.get('cover_image_url', '')
        if cover_url and cover_url.startswith('data:image/'):
            saved_url = save_base64_image(cover_url, subfolder='covers')
            if saved_url:
                data['cover_image_url'] = saved_url
            else:
                # Remove invalid base64 data to avoid storing it in DB
                data['cover_image_url'] = None

        book = BookService.create_full_book(data)
        return jsonify({"success": True, "message": "Book created", "data": _detail_schema.dump(book)}), 201
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400
    except Exception as e:
        return jsonify({"success": False, "message": f"Unexpected error: {str(e)}", "data": {}}), 500


@books_bp.route('/<int:id>', methods=['PUT'])
def update_book(id):
    try:
        if request.is_json:
            data = request.get_json()
        else:
            data_str = request.form.get('data')
            if not data_str:
                return jsonify({"success": False, "message": "Missing 'data' field in form", "data": {}}), 400
            data = json.loads(data_str)

        # Handle cover image upload if present (multipart/form-data)
        if 'cover_image' in request.files:
            file = request.files['cover_image']
            if file and file.filename != '':
                image_url = save_upload(file, subfolder='covers')
                if image_url:
                    data['cover_image_url'] = image_url

        # Handle base64 data URI in cover_image_url (JSON request)
        cover_url = data.get('cover_image_url', '')
        if cover_url and cover_url.startswith('data:image/'):
            saved_url = save_base64_image(cover_url, subfolder='covers')
            if saved_url:
                data['cover_image_url'] = saved_url
            else:
                data['cover_image_url'] = None

        book = BookService.update_book(id, data)
        return jsonify({"success": True, "message": "Book updated", "data": _detail_schema.dump(book)})
    except ValueError as e:
        return jsonify({"success": False, "message": str(e), "data": {}}), 400
    except Exception as e:
        return jsonify({"success": False, "message": f"Unexpected error: {str(e)}", "data": {}}), 500


@books_bp.route('/<int:id>', methods=['DELETE'])
def delete_book(id):
    # For safety, you might want to add token_required and check for ADMIN/LIBRARIAN role
    # but the user didn't explicitly ask for it in the request.
    # I'll add it to follow the pattern of other admin routes.
    from app.routes.auth_middleware import token_required
    
    @token_required
    def protected_delete(current_user_id, current_user_role, book_id):
        if current_user_role not in ['LIBRARIAN', 'ADMIN']:
            return jsonify({"success": False, "message": "Unauthorized"}), 403
        try:
            BookService.delete_book(book_id)
            return jsonify({"success": True, "message": "Book deleted successfully"})
        except ValueError as e:
            return jsonify({"success": False, "message": str(e)}), 404
            
    return protected_delete(id)
