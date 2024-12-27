import os
from minio import Minio
from minio.error import S3Error
from app.config import MINIO_HOST, MINIO_ACCESS_KEY, MINIO_SECRET_KEY, BUCKET_NAME

minio_client = Minio(
    MINIO_HOST,
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=False,
)

try:
    if not minio_client.bucket_exists(BUCKET_NAME):
        minio_client.make_bucket(BUCKET_NAME)
except S3Error as e:
    print(f"Ошибка при создании бакета: {str(e)}")
