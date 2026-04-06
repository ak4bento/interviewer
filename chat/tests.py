from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import ChatSession, Message
from knowledge.models import Knowledge

User = get_user_model()


class ChatModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123",
        )

    def test_create_chat_session(self):
        session = ChatSession.objects.create(
            owner=self.user,
            title="Test Session",
            is_public=False,
        )
        self.assertEqual(session.title, "Test Session")
        self.assertEqual(session.owner, self.user)
        self.assertFalse(session.is_public)

    def test_create_message(self):
        session = ChatSession.objects.create(owner=self.user, title="Test")
        message = Message.objects.create(
            session=session,
            role="user",
            content="Hello!",
        )
        self.assertEqual(message.role, "user")
        self.assertEqual(message.content, "Hello!")

    def test_chat_session_str(self):
        session = ChatSession.objects.create(owner=self.user, title="Test")
        self.assertEqual(str(session), f"Test ({self.user.username})")

    def test_message_str(self):
        session = ChatSession.objects.create(owner=self.user, title="Test")
        message = Message.objects.create(
            session=session, role="user", content="Hello world!"
        )
        self.assertEqual(str(message), "user: Hello world!")


class ChatViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123",
        )
        self.client = Client()
        self.client.login(username="testuser", password="testpass123")
        self.session = ChatSession.objects.create(owner=self.user, title="Test Chat")

    def test_chat_list_view(self):
        response = self.client.get(reverse("chat:chat_list"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "chat/list.html")

    def test_chat_view(self):
        response = self.client.get(
            reverse("chat:chat", kwargs={"session_id": self.session.id})
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "chat/chat.html")

    def test_chat_delete_view(self):
        response = self.client.post(
            reverse("chat:delete", kwargs={"session_id": self.session.id})
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(ChatSession.objects.filter(id=self.session.id).exists())

    def test_user_isolation(self):
        other_user = User.objects.create_user(
            username="otheruser", password="testpass123"
        )
        other_session = ChatSession.objects.create(
            owner=other_user, title="Other Session"
        )
        response = self.client.get(
            reverse("chat:chat", kwargs={"session_id": other_session.id})
        )
        self.assertEqual(response.status_code, 404)


class PublicChatTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123",
        )
        self.public_session = ChatSession.objects.create(
            owner=self.user,
            title="Public Chat",
            is_public=True,
        )
        self.private_session = ChatSession.objects.create(
            owner=self.user,
            title="Private Chat",
            is_public=False,
        )

    def test_public_chat_accessible(self):
        response = self.client.get(
            reverse("chat:public_chat", kwargs={"session_id": self.public_session.id})
        )
        self.assertEqual(response.status_code, 200)

    def test_private_chat_not_accessible_publicly(self):
        response = self.client.get(
            reverse("chat:public_chat", kwargs={"session_id": self.private_session.id})
        )
        self.assertEqual(response.status_code, 404)


class SimilarityTest(TestCase):
    def test_cosine_similarity_identical(self):
        from knowledge.services.similarity import cosine_similarity

        vec = [1.0, 0.0, 0.0]
        self.assertAlmostEqual(cosine_similarity(vec, vec), 1.0)

    def test_cosine_similarity_orthogonal(self):
        from knowledge.services.similarity import cosine_similarity

        vec1 = [1.0, 0.0, 0.0]
        vec2 = [0.0, 1.0, 0.0]
        self.assertAlmostEqual(cosine_similarity(vec1, vec2), 0.0)

    def test_cosine_similarity_empty(self):
        from knowledge.services.similarity import cosine_similarity

        self.assertEqual(cosine_similarity([], [1.0, 2.0]), 0.0)
