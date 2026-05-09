from app.extensions import db
from app.models.domain import Tag, FaqKb, LoanPolicy, Role

def seed_data():
    # 1. Seed Roles (Already handled in app/__init__.py, but good to ensure)
    roles = ['STUDENT', 'FACULTY', 'EMPLOYEE', 'LIBRARIAN', 'ADMIN']
    for rname in roles:
        if not Role.query.filter_by(name=rname).first():
            db.session.add(Role(name=rname))
    
    # 2. Seed Loan Policy
    if not LoanPolicy.query.get(1):
        policy = LoanPolicy(
            id=1,
            deposit_amount=500.00,
            student_max_active_loans=3,
            faculty_max_active_loans=5,
            loan_days=14
        )
        db.session.add(policy)

    # 3. Seed Tags
    tags = ['برمجة', 'تاريخ', 'خيال علمي', 'رياضيات', 'أدب عربي', 'ذكاء اصطناعي', 'علم نفس']
    for tname in tags:
        if not Tag.query.filter_by(name=tname).first():
            db.session.add(Tag(name=tname))
    
    db.session.commit() # Commit to get Tag IDs if needed

    # 4. Seed FAQs
    faqs = [
        {
            "q": "كيف يمكنني استعارة كتاب؟",
            "a": "يجب أن يكون لديك حساب نشط وتأمين مدفوع. يمكنك بعدها زيارة المكتبة أو استخدام التطبيق لطلب الكتاب واستلامه من الموظف.",
            "tags": ['برمجة', 'ذكاء اصطناعي']
        },
        {
            "q": "ما هي أقصى مدة للاستعارة؟",
            "a": "المدة القصوى للإعارة هي 14 يوماً للطلاب وأعضاء الهيئة التدريسية، ويمكن تمديدها في حالات خاصة.",
            "tags": ['تاريخ']
        },
        {
            "q": "كم تبلغ رسوم التأمين؟",
            "a": "مبلغ التأمين الإلزامي هو 500 ليرة سورية، وهو مبلغ مسترد عند إغلاق الحساب في حال عدم وجود غرامات معلقة.",
            "tags": []
        }
    ]
    
    for faq_data in faqs:
        if not FaqKb.query.filter_by(question=faq_data['q']).first():
            faq = FaqKb(question=faq_data['q'], answer=faq_data['a'])
            for tname in faq_data['tags']:
                tag = Tag.query.filter_by(name=tname).first()
                if tag:
                    faq.tags.append(tag)
            db.session.add(faq)

    db.session.commit()
