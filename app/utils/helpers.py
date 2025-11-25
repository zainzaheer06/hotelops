
# =============================================================================
# app/utils/helpers.py
# =============================================================================

import os
import uuid
from PIL import Image
from flask import current_app
import boto3
from botocore.exceptions import ClientError

def save_uploaded_file(file, folder='general'):
    """Save uploaded file and return file path"""
    if not file:
        return None
    
    # Generate unique filename
    filename = str(uuid.uuid4()) + '.' + file.filename.rsplit('.', 1)[1].lower()
    
    # Create upload directory if it doesn't exist
    upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], folder)
    os.makedirs(upload_dir, exist_ok=True)
    
    file_path = os.path.join(upload_dir, filename)
    file.save(file_path)
    
    # Resize image if it's an image file
    if file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
        resize_image(file_path)
    
    return file_path

def resize_image(file_path, max_size=(1024, 1024)):
    """Resize image to maximum dimensions"""
    try:
        with Image.open(file_path) as img:
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            img.save(file_path, optimize=True, quality=85)
    except Exception as e:
        current_app.logger.error(f"Image resize error: {str(e)}")

def upload_to_s3(file_path, bucket_name, object_name=None):
    """Upload file to AWS S3"""
    if object_name is None:
        object_name = os.path.basename(file_path)
    
    s3_client = boto3.client(
        's3',
        aws_access_key_id=current_app.config['AWS_ACCESS_KEY_ID'],
        aws_secret_access_key=current_app.config['AWS_SECRET_ACCESS_KEY']
    )
    
    try:
        s3_client.upload_file(file_path, bucket_name, object_name)
        return f"https://{bucket_name}.s3.amazonaws.com/{object_name}"
    except ClientError as e:
        current_app.logger.error(f"S3 upload error: {str(e)}")
        return None