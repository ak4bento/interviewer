from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Knowledge
from .serializers import KnowledgeSerializer
from .services.ollama import generate_embedding


class KnowledgeListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = KnowledgeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Knowledge.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        content = serializer.validated_data.get("content", "")
        title = serializer.validated_data.get("title", "")
        embedding = generate_embedding(title + " " + content)
        serializer.save(user=self.request.user, embedding=embedding)


class KnowledgeDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = KnowledgeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Knowledge.objects.filter(user=self.request.user)

    def perform_update(self, serializer):
        content = serializer.validated_data.get("content", self.get_object().content)
        title = serializer.validated_data.get("title", self.get_object().title)
        embedding = generate_embedding(title + " " + content)
        serializer.save(embedding=embedding)
