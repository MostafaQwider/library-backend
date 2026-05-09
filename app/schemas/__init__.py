from marshmallow import Schema, fields


# ─── User ────────────────────────────────────────────────────────────────────

class UserSchema(Schema):
    id = fields.Int(dump_only=True)
    university_number = fields.Str()
    full_name = fields.Str()
    email = fields.Email()
    phone = fields.Str()
    role = fields.Method("get_role_name")
    status = fields.Str()
    created_at = fields.DateTime()
    deposit = fields.Nested('UserDepositSchema', dump_only=True)

    def get_role_name(self, obj):
        return obj.role.name if obj.role else None


class UserDepositSchema(Schema):
    amount = fields.Float(attribute="deposit_amount")
    currency = fields.Str()
    status = fields.Str()


# ─── Author ──────────────────────────────────────────────────────────────────

class AuthorSchema(Schema):
    id = fields.Int(dump_only=True)
    full_name = fields.Str()


# ─── Publisher ───────────────────────────────────────────────────────────────

class PublisherSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str()


# ─── Category ────────────────────────────────────────────────────────────────

class CategorySchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str()


# ─── Location ────────────────────────────────────────────────────────────────

class LocationSchema(Schema):
    id = fields.Int(dump_only=True)
    library_name = fields.Str()
    floor = fields.Str()
    section = fields.Str()
    aisle = fields.Str()
    shelf = fields.Str()
    position = fields.Str()


# ─── Book Copy ───────────────────────────────────────────────────────────────

class BookCopySchema(Schema):
    id = fields.Int(dump_only=True)
    book_id = fields.Int()
    copy_code = fields.Str()
    barcode_value = fields.Str()
    status = fields.Str()
    location_id = fields.Int()
    location = fields.Nested(LocationSchema, dump_only=True)
    acquired_at = fields.Date()


# ─── Book (list view — lightweight) ──────────────────────────────────────────

class BookListSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str()
    isbn = fields.Str()
    language = fields.Str()
    publish_year = fields.Int()
    cover_image_url = fields.Str()
    summary = fields.Str()
    category_id = fields.Int()
    category = fields.Nested(CategorySchema, dump_only=True)
    publisher = fields.Nested(PublisherSchema, dump_only=True)
    authors = fields.List(fields.Nested(AuthorSchema), dump_only=True)
    copies = fields.List(fields.Nested(BookCopySchema), dump_only=True)


# ─── Book (detail view — full nested) ────────────────────────────────────────

class BookDetailSchema(BookListSchema):
    summary = fields.Str()
    description = fields.Str()
    copies = fields.List(fields.Nested(BookCopySchema), dump_only=True)


# Aliases kept for backward compatibility with existing routes
BookSchema = BookListSchema


# ─── Loan ────────────────────────────────────────────────────────────────────

class LoanSchema(Schema):
    id = fields.Int()
    user_id = fields.Int()
    book_id = fields.Int()
    copy_id = fields.Int()
    loaned_at = fields.DateTime()
    due_at = fields.DateTime()
    returned_at = fields.DateTime()
    status = fields.Str()
    book = fields.Nested(BookListSchema, dump_only=True)
    copy = fields.Nested(BookCopySchema, dump_only=True)
    user = fields.Nested('UserSchema', dump_only=True)


# ─── Fine ────────────────────────────────────────────────────────────────────

class FineSchema(Schema):
    id = fields.Int()
    loan_id = fields.Int()
    amount = fields.Float()
    status = fields.Str()
    reason = fields.Str(attribute="fine_type")
    created_at = fields.DateTime()
    user = fields.Nested('UserSchema', dump_only=True)
    loan = fields.Nested('LoanSchema', dump_only=True)


# ─── Chat ────────────────────────────────────────────────────────────────────

class ChatSessionSchema(Schema):
    id = fields.Int()
    status = fields.Str()
    created_at = fields.DateTime()


class ChatMessageSchema(Schema):
    id = fields.Int()
    sender_id = fields.Int()
    message = fields.Str()
    created_at = fields.DateTime()


# ─── Notification ────────────────────────────────────────────────────────────

class NotificationSchema(Schema):
    id = fields.Int()
    message = fields.Str()
    is_read = fields.Bool()
    created_at = fields.DateTime()


# ─── Tag ─────────────────────────────────────────────────────────────────────

class TagSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)


# ─── FAQ ─────────────────────────────────────────────────────────────────────

class FaqSchema(Schema):
    id = fields.Int(dump_only=True)
    question = fields.Str(required=True)
    answer = fields.Str(required=True)
    tags = fields.List(fields.Nested(TagSchema), dump_only=True)
    tag_ids = fields.List(fields.Int(), load_only=True)


# ─── Loan Policy ─────────────────────────────────────────────────────────────

class LoanPolicySchema(Schema):
    id = fields.Int(dump_only=True)
    deposit_amount = fields.Float()
    student_max_active_loans = fields.Int()
    faculty_max_active_loans = fields.Int()
    loan_days = fields.Int()
    updated_at = fields.DateTime(dump_only=True)


# ─── Recommendation ──────────────────────────────────────────────────────────

class RecommendationSchema(Schema):
    id = fields.Int(dump_only=True)
    user_id = fields.Int()
    book_id = fields.Int()
    rating = fields.Float()
    score = fields.Float()
    generated_at = fields.DateTime(dump_only=True)
    user = fields.Nested('UserSchema', dump_only=True)
    book = fields.Nested('BookListSchema', dump_only=True)
