import uuid
from django.db import models
from django.conf import settings


class Knowledge(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="knowledge_items",
    )
    title = models.CharField(max_length=255)
    content = models.TextField()
    embedding = models.JSONField(null=True, blank=True)
    file = models.FileField(upload_to="knowledge_files/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
