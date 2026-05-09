import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', '4a7956707af2aa6582dc519db7bba52d5260263df195852b0f4dcb26830f1594')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'mysql+mysqlconnector://root:library12345@localhost/library_system')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload configuration
    UPLOAD_FOLDER = os.path.join('app', 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB limit

