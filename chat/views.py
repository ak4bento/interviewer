from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json

from .models import ChatSession, Message
from .services.rag import get_context_for_user, generate_ai_response


class ChatListView(LoginRequiredMixin, View):
    def get(self, request):
        sessions = ChatSession.objects.filter(owner=request.user)
        return render(request, "chat/list.html", {"sessions": sessions})


class ChatCreateView(LoginRequiredMixin, View):
    def post(self, request):
        title = request.POST.get("title", "New Chat")
        is_public = request.POST.get("is_public") == "on"
        session = ChatSession.objects.create(
            owner=request.user,
            title=title,
            is_public=is_public,
        )
        return redirect("chat:chat", session_id=session.id)


class ChatView(LoginRequiredMixin, View):
    def get(self, request, session_id):
        session = get_object_or_404(ChatSession, id=session_id, owner=request.user)
        messages = Message.objects.filter(session=session)
        return render(
            request, "chat/chat.html", {"session": session, "messages": messages}
        )


class ChatDeleteView(LoginRequiredMixin, View):
    def post(self, request, session_id):
        session = get_object_or_404(ChatSession, id=session_id, owner=request.user)
        session.delete()
        messages.success(request, "Chat session deleted.")
        return redirect("chat:chat_list")


class SendMessageView(LoginRequiredMixin, View):
    @method_decorator(csrf_exempt)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, session_id):
        session = get_object_or_404(ChatSession, id=session_id, owner=request.user)

        try:
            data = json.loads(request.body)
            content = data.get("content", "").strip()
        except json.JSONDecodeError:
            content = request.POST.get("content", "").strip()

        if not content:
            return JsonResponse({"error": "Message content is required"}, status=400)

        user_message = Message.objects.create(
            session=session,
            role="user",
            content=content,
        )

        context = get_context_for_user(content, request.user)
        chat_history = list(
            Message.objects.filter(session=session).values("role", "content")
        )
        ai_response = generate_ai_response(content, context, chat_history)

        ai_message = Message.objects.create(
            session=session,
            role="ai",
            content=ai_response,
        )

        session.save()

        return JsonResponse(
            {
                "user_message": {
                    "id": str(user_message.id),
                    "role": user_message.role,
                    "content": user_message.content,
                    "created_at": user_message.created_at.isoformat(),
                },
                "ai_message": {
                    "id": str(ai_message.id),
                    "role": ai_message.role,
                    "content": ai_message.content,
                    "created_at": ai_message.created_at.isoformat(),
                },
            }
        )


class PublicChatView(View):
    def get(self, request, session_id):
        session = get_object_or_404(ChatSession, id=session_id, is_public=True)
        messages = Message.objects.filter(session=session)
        return render(
            request,
            "chat/public_chat.html",
            {
                "session": session,
                "messages": messages,
            },
        )

    def post(self, request, session_id):
        session = get_object_or_404(ChatSession, id=session_id, is_public=True)

        content = request.POST.get("content", "").strip()
        if not content:
            return redirect("chat:public_chat", session_id=session_id)

        user_message = Message.objects.create(
            session=session,
            role="user",
            content=content,
        )

        context = get_context_for_user(content, session.owner)
        chat_history = list(
            Message.objects.filter(session=session).values("role", "content")
        )
        ai_response = generate_ai_response(content, context, chat_history)

        Message.objects.create(
            session=session,
            role="ai",
            content=ai_response,
        )

        session.save()
        return redirect("chat:public_chat", session_id=session_id)
