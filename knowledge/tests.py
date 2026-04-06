from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Knowledge

User = get_user_model()


class KnowledgeModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123",
        )

    def test_create_knowledge(self):
        knowledge = Knowledge.objects.create(
            user=self.user,
            title="Test Knowledge",
            content="This is test content.",
        )
        self.assertEqual(knowledge.title, "Test Knowledge")
        self.assertEqual(knowledge.user, self.user)
        self.assertIsNotNone(knowledge.created_at)

    def test_knowledge_str(self):
        knowledge = Knowledge.objects.create(
            user=self.user,
            title="Test Title",
            content="Content",
        )
        self.assertEqual(str(knowledge), "Test Title")

    def test_knowledge_ordering(self):
        k1 = Knowledge.objects.create(
            user=self.user, title="First", content="Content 1"
        )
        k2 = Knowledge.objects.create(
            user=self.user, title="Second", content="Content 2"
        )
        items = Knowledge.objects.filter(user=self.user)
        self.assertEqual(items[0], k2)


class KnowledgeViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123",
        )
        self.client = Client()
        self.client.login(username="testuser", password="testpass123")

    def test_list_view(self):
        response = self.client.get(reverse("knowledge:list"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "knowledge/list.html")

    def test_create_view_get(self):
        response = self.client.get(reverse("knowledge:create"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "knowledge/form.html")

    def test_detail_view(self):
        knowledge = Knowledge.objects.create(
            user=self.user,
            title="Test",
            content="Content",
        )
        response = self.client.get(
            reverse("knowledge:detail", kwargs={"pk": knowledge.pk})
        )
        self.assertEqual(response.status_code, 200)

    def test_delete_view(self):
        knowledge = Knowledge.objects.create(
            user=self.user,
            title="To Delete",
            content="Content",
        )
        response = self.client.post(
            reverse("knowledge:delete", kwargs={"pk": knowledge.pk})
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Knowledge.objects.filter(pk=knowledge.pk).exists())

    def test_user_isolation(self):
        other_user = User.objects.create_user(
            username="otheruser", password="testpass123"
        )
        knowledge = Knowledge.objects.create(
            user=other_user,
            title="Other User Knowledge",
            content="Content",
        )
        response = self.client.get(
            reverse("knowledge:detail", kwargs={"pk": knowledge.pk})
        )
        self.assertEqual(response.status_code, 404)


class KnowledgeAPITest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123",
        )
        self.client = Client()
        self.client.login(username="testuser", password="testpass123")

    def test_api_list(self):
        Knowledge.objects.create(user=self.user, title="API Test", content="Content")
        response = self.client.get(reverse("knowledge:api_list_create"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

    def test_api_create(self):
        response = self.client.post(
            reverse("knowledge:api_list_create"),
            {
                "title": "API Created",
                "content": "API content",
            },
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Knowledge.objects.filter(title="API Created").exists())

    def test_api_detail(self):
        knowledge = Knowledge.objects.create(
            user=self.user, title="API Detail", content="Content"
        )
        response = self.client.get(
            reverse("knowledge:api_detail", kwargs={"pk": knowledge.pk})
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["title"], "API Detail")

    def test_api_unauthenticated(self):
        self.client.logout()
        response = self.client.get(reverse("knowledge:api_list_create"))
        self.assertEqual(response.status_code, 403)
