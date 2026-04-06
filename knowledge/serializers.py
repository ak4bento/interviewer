from rest_framework import serializers
from .models import Knowledge


class KnowledgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Knowledge
        fields = ["id", "title", "content", "file", "created_at", "updated_at"]
        read_only_fields = ["id", "embedding", "created_at", "updated_at"]

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)
