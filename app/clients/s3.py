from aiobotocore.session import get_session
from app.config import settings
import uuid

class MinioClient:
    def __init__(self):
        self.session = get_session()
        self.endpoint = settings.minio_endpoint
        self.access_key = settings.minio_access_key
        self.secret_key = settings.minio_secret_key
        self.secure = settings.minio_secure
        self.bucket = settings.minio_bucket



minio_client = MinioClient()