import os
import uuid
import base64
import re
from werkzeug.utils import secure_filename
from flask import current_app

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# Mapping from MIME types to file extensions
MIME_TO_EXT = {
    'image/png': 'png',
    'image/jpeg': 'jpg',
    'image/jpg': 'jpg',
    'image/gif': 'gif',
    'image/webp': 'webp',
}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_upload(file, subfolder=''):
    """Save an uploaded file (from multipart/form-data)."""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Add a unique prefix to avoid collisions
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        
        upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], subfolder)
        if not os.path.exists(upload_path):
            os.makedirs(upload_path)
            
        file_path = os.path.join(upload_path, unique_filename)
        file.save(file_path)
        
        # Return the relative URL for public access
        return f"/static/uploads/{subfolder}/{unique_filename}".replace('//', '/')
    return None

def save_base64_image(data_uri, subfolder=''):
    """
    Decode a base64 data URI (e.g. data:image/png;base64,iVBORw0KGgo...)
    and save it as a file. Returns the relative URL or None on failure.
    """
    # Parse the data URI
    match = re.match(r'^data:(image/\w+);base64,(.+)$', data_uri, re.DOTALL)
    if not match:
        return None
    
    mime_type = match.group(1)
    base64_data = match.group(2)
    
    # Get file extension from MIME type
    ext = MIME_TO_EXT.get(mime_type)
    if not ext:
        return None
    
    # Decode the base64 data
    try:
        image_bytes = base64.b64decode(base64_data)
    except Exception:
        return None
    
    # Generate a unique filename
    unique_filename = f"{uuid.uuid4().hex}.{ext}"
    
    upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], subfolder)
    if not os.path.exists(upload_path):
        os.makedirs(upload_path)
    
    file_path = os.path.join(upload_path, unique_filename)
    
    # Write the image bytes to disk
    with open(file_path, 'wb') as f:
        f.write(image_bytes)
    
    return f"/static/uploads/{subfolder}/{unique_filename}".replace('//', '/')
