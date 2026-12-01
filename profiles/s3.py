from functools import lru_cache
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from django.conf import settings

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_BYTES = 5 * 1024 * 1024  # 5 MB


class UploadError(Exception):
    pass


@lru_cache(maxsize=1)
def _client():
    if not settings.AWS_STORAGE_BUCKET_NAME:
        raise UploadError("AWS_STORAGE_BUCKET_NAME not set in .env")
    return boto3.client(
        "s3",
        region_name=settings.AWS_S3_REGION_NAME,
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
    )


def validate_upload(uploaded_file):
    if not uploaded_file:
        raise UploadError("Please choose a file.")
    content_type = (uploaded_file.content_type or "").lower()
    if content_type not in ALLOWED_TYPES:
        raise UploadError(
            f"Unsupported type '{content_type or 'unknown'}'. Use JPEG, PNG, WEBP or GIF."
        )
    if uploaded_file.size > MAX_BYTES:
        raise UploadError("File is larger than 5 MB.")


def upload_photo(uploaded_file, key):
    try:
        _client().upload_fileobj(
            uploaded_file,
            settings.AWS_STORAGE_BUCKET_NAME,
            key,
            ExtraArgs={
                "ContentType": uploaded_file.content_type,
                "ACL": "private",
                "CacheControl": "private, max-age=3600",
            },
        )
    except (BotoCoreError, ClientError) as exc:
        raise UploadError(f"S3 upload failed: {exc}") from exc


def presigned_url(key, expires=None):
    expires = expires or settings.AWS_PRESIGNED_URL_EXPIRY
    try:
        return _client().generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.AWS_STORAGE_BUCKET_NAME, "Key": key},
            ExpiresIn=expires,
        )
    except (BotoCoreError, ClientError) as exc:
        raise UploadError(f"Could not build presigned URL: {exc}") from exc