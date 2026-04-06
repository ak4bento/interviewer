from django.urls import path
from . import views
from .api_views import KnowledgeListCreateAPIView, KnowledgeDetailAPIView

app_name = "knowledge"

urlpatterns = [
    path("", views.KnowledgeListView.as_view(), name="list"),
    path("create/", views.KnowledgeCreateView.as_view(), name="create"),
    path("<uuid:pk>/", views.KnowledgeDetailView.as_view(), name="detail"),
    path("<uuid:pk>/update/", views.KnowledgeUpdateView.as_view(), name="update"),
    path("<uuid:pk>/delete/", views.KnowledgeDeleteView.as_view(), name="delete"),
    path("api/", KnowledgeListCreateAPIView.as_view(), name="api_list_create"),
    path("api/<uuid:pk>/", KnowledgeDetailAPIView.as_view(), name="api_detail"),
]
