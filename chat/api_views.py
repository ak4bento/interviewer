from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import get_object_or_404
from .models import ChatSession, Message
from .serializers import (
    ChatSessionSerializer,
    ChatSessionCreateSerializer,
    MessageSerializer,
    ChatMessageRequestSerializer,
)
from .services.rag import get_context_for_user, generate_ai_response


class ChatSessionListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ChatSessionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ChatSession.objects.filter(owner=self.request.user)

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ChatSessionCreateSerializer
        return ChatSessionSerializer


class ChatSessionDetailAPIView(generics.RetrieveDestroyAPIView):
    serializer_class = ChatSessionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ChatSession.objects.filter(owner=self.request.user)


class ChatMessageListAPIView(generics.ListAPIView):
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        session_id = self.kwargs["session_id"]
        return Message.objects.filter(
            session_id=session_id, session__owner=self.request.user
        )


class ChatSendMessageAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, session_id):
        session = get_object_or_404(ChatSession, id=session_id, owner=request.user)

        serializer = ChatMessageRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        content = serializer.validated_data["content"]

        user_message = Message.objects.create(
            session=session, role="user", content=content
        )

        context = get_context_for_user(content, request.user)
        chat_history = list(
            Message.objects.filter(session=session).values("role", "content")
        )
        ai_response = generate_ai_response(content, context, chat_history)

        ai_message = Message.objects.create(
            session=session, role="ai", content=ai_response
        )

        session.save()

        return Response(
            {
                "user_message": MessageSerializer(user_message).data,
                "ai_message": MessageSerializer(ai_message).data,
            },
            status=status.HTTP_201_CREATED,
        )


class PublicChatAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, session_id):
        session = get_object_or_404(ChatSession, id=session_id, is_public=True)
        messages = Message.objects.filter(session=session)
        return Response(
            {
                "session": ChatSessionSerializer(session).data,
                "messages": MessageSerializer(messages, many=True).data,
            }
        )

    def post(self, request, session_id):
        session = get_object_or_404(ChatSession, id=session_id, is_public=True)

        serializer = ChatMessageRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        content = serializer.validated_data["content"]

        user_message = Message.objects.create(
            session=session, role="user", content=content
        )

        context = get_context_for_user(content, session.owner)
        chat_history = list(
            Message.objects.filter(session=session).values("role", "content")
        )
        ai_response = generate_ai_response(content, context, chat_history)

        ai_message = Message.objects.create(
            session=session, role="ai", content=ai_response
        )

        session.save()

        return Response(
            {
                "user_message": MessageSerializer(user_message).data,
                "ai_message": MessageSerializer(ai_message).data,
            },
            status=status.HTTP_201_CREATED,
        )
