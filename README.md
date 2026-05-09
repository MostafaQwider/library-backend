# Library Backend System

## وصف المشروع

نظام خلفية لإدارة مكتبة إلكترونية، مبني باستخدام Flask و SQLAlchemy. يوفر API لإدارة الكتب، المستخدمين، الإعارات، الغرامات، والمزيد من الوظائف المتعلقة بإدارة المكتبة.

## المتطلبات

- Python 3.8 أو أحدث
- MySQL Server
- Git

## خطوات التثبيت والتشغيل

### 1. استنساخ المستودع

إذا كنت عضو مطور في المستودع على GitHub، قم باستنساخ المشروع:

```bash
git clone https://github.com/MostafaQwider/library-backend.git
cd library-backend
```

### 2. إنشاء بيئة افتراضية

```bash
python -m venv venv
venv\Scripts\activate  # على Windows
# أو source venv/bin/activate على Linux/Mac
```

### 3. تثبيت التبعيات

```bash
pip install -r requirements.txt
```

### 4. إعداد قاعدة البيانات

- قم بتثبيت MySQL Server إذا لم يكن مثبتاً.
- أنشئ قاعدة بيانات جديدة باسم `library_system`:

```sql
CREATE DATABASE library_system;
```

- تأكد من أن إعدادات قاعدة البيانات في `app/config/__init__.py` صحيحة. الإعدادات الافتراضية:

```python
SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://root:library12345@localhost/library_system'
```

إذا كانت كلمة المرور أو اسم المستخدم مختلفة، قم بتعديل المتغير `DATABASE_URL` في متغيرات البيئة أو مباشرة في الملف.

### 5. إنشاء الجداول والبيانات الأولية

```bash
python -c "from app import create_app; app = create_app(); app.app_context().push(); from app.extensions import db; db.create_all()"
```

ثم قم بتشغيل الـ seeder لإضافة البيانات الأولية:

```bash
python -c "from app import create_app; app = create_app(); app.app_context().push(); from app.utils.seeder import seed_data; seed_data()"
```

### 6. تشغيل التطبيق

```bash
python run.py
```

سيتم تشغيل الخادم على `http://localhost:5000`.

## API Endpoints

التطبيق يوفر API endpoints تحت `/api/` للعديد من الوظائف مثل:

- `/api/users` - إدارة المستخدمين
- `/api/books` - إدارة الكتب
- `/api/loans` - إدارة الإعارات
- `/api/fines` - إدارة الغرامات
- وغيرها...

## كيفية المساهمة

بما أنك عضو مطور في المستودع:

1. تأكد من أن لديك أحدث نسخة من الكود:

```bash
git pull origin main
```

2. أنشئ فرع جديد للتعديلات:

```bash
git checkout -b feature/your-feature-name
```

3. قم بإجراء التعديلات المطلوبة.

4. اختبر التعديلات محلياً.

5. أرسل commit:

```bash
git add .
git commit -m "وصف التعديلات"
git push origin feature/your-feature-name
```

6. أنشئ Pull Request على GitHub لدمج التعديلات في الفرع الرئيسي.

7. بعد الموافقة على PR، يمكنك دمج التعديلات:

```bash
git checkout main
git pull origin main
```

## ملاحظات إضافية

- تأكد من عدم رفع ملفات حساسة مثل كلمات المرور إلى Git.
- استخدم متغيرات البيئة للإعدادات الحساسة.
- للإنتاج، قم بتعطيل `debug=True` في `run.py`.

## الدعم

إذا واجهت أي مشاكل، يرجى التواصل مع فريق التطوير أو فتح issue في المستودع.