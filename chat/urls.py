from django.urls import path
from . import views
from .api_views import (
    ChatSessionListCreateAPIView,
    ChatSessionDetailAPIView,
    ChatMessageListAPIView,
    ChatSendMessageAPIView,
    PublicChatAPIView,
)

app_name = "chat"

urlpatterns = [
    path("", views.ChatListView.as_view(), name="chat_list"),
    path("create/", views.ChatCreateView.as_view(), name="create"),
    path("<uuid:session_id>/", views.ChatView.as_view(), name="chat"),
    path(
        "<uuid:session_id>/send/", views.SendMessageView.as_view(), name="send_message"
    ),
    path("<uuid:session_id>/delete/", views.ChatDeleteView.as_view(), name="delete"),
    path(
        "public/<uuid:session_id>/", views.PublicChatView.as_view(), name="public_chat"
    ),
    path("api/sessions/", ChatSessionListCreateAPIView.as_view(), name="api_sessions"),
    path(
        "api/sessions/<uuid:pk>/",
        ChatSessionDetailAPIView.as_view(),
        name="api_session_detail",
    ),
    path(
        "api/sessions/<uuid:session_id>/messages/",
        ChatMessageListAPIView.as_view(),
        name="api_messages",
    ),
    path(
        "api/sessions/<uuid:session_id>/send/",
        ChatSendMessageAPIView.as_view(),
        name="api_send_message",
    ),
    path(
        "api/public/<uuid:session_id>/",
        PublicChatAPIView.as_view(),
        name="api_public_chat",
    ),
]
