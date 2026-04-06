from django.contrib import admin
from .models import Knowledge


@admin.register(Knowledge)
class KnowledgeAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "created_at", "updated_at")
    list_filter = ("user", "created_at")
    search_fields = ("title", "content")
    readonly_fields = ("id", "created_at", "updated_at")
