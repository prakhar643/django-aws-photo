import uuid
from pathlib import Path
from django.db import models


def photo_key(instance, filename):
    """Build a unique, collision‑free S3 key, preserving the file extension."""
    ext = Path(filename).suffix.lower() or ".jpg"
    return f"profiles/{uuid.uuid4().hex}{ext}"


class Profile(models.Model):
    display_name = models.CharField(max_length=100)
    # The file itself lives in S3; the DB only stores the object key.
    photo_key = models.CharField(max_length=255, blank=True)
    photo_content_type = models.CharField(max_length=100, blank=True)
    photo_bytes = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.display_name