from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.contrib import messages
from .models import Knowledge
from .forms import KnowledgeForm
from .services.ollama import generate_embedding
from .services.similarity import find_similar_knowledge


class KnowledgeListView(LoginRequiredMixin, View):
    def get(self, request):
        knowledge_items = Knowledge.objects.filter(user=request.user)
        return render(
            request, "knowledge/list.html", {"knowledge_items": knowledge_items}
        )


class KnowledgeCreateView(LoginRequiredMixin, View):
    def get(self, request):
        form = KnowledgeForm()
        return render(
            request, "knowledge/form.html", {"form": form, "action": "Create"}
        )

    def post(self, request):
        form = KnowledgeForm(request.POST, request.FILES)
        if form.is_valid():
            knowledge = form.save(commit=False)
            knowledge.user = request.user

            if request.FILES.get("file"):
                knowledge.content = self._extract_file_content(request.FILES["file"])

            knowledge.embedding = generate_embedding(
                knowledge.title + " " + knowledge.content
            )
            knowledge.save()
            messages.success(request, "Knowledge created successfully.")
            return redirect("knowledge:list")
        return render(
            request, "knowledge/form.html", {"form": form, "action": "Create"}
        )

    def _extract_file_content(self, file) -> str:
        try:
            content = file.read().decode("utf-8")
            return content[:10000]
        except Exception:
            return ""


class KnowledgeDetailView(LoginRequiredMixin, View):
    def get(self, request, pk):
        knowledge = get_object_or_404(Knowledge, pk=pk, user=request.user)
        return render(request, "knowledge/detail.html", {"knowledge": knowledge})


class KnowledgeUpdateView(LoginRequiredMixin, View):
    def get(self, request, pk):
        knowledge = get_object_or_404(Knowledge, pk=pk, user=request.user)
        form = KnowledgeForm(instance=knowledge)
        return render(
            request,
            "knowledge/form.html",
            {"form": form, "action": "Update", "knowledge": knowledge},
        )

    def post(self, request, pk):
        knowledge = get_object_or_404(Knowledge, pk=pk, user=request.user)
        form = KnowledgeForm(request.POST, request.FILES, instance=knowledge)
        if form.is_valid():
            knowledge = form.save(commit=False)

            if request.FILES.get("file"):
                knowledge.content = self._extract_file_content(request.FILES["file"])

            knowledge.embedding = generate_embedding(
                knowledge.title + " " + knowledge.content
            )
            knowledge.save()
            messages.success(request, "Knowledge updated successfully.")
            return redirect("knowledge:list")
        return render(
            request,
            "knowledge/form.html",
            {"form": form, "action": "Update", "knowledge": knowledge},
        )

    def _extract_file_content(self, file) -> str:
        try:
            content = file.read().decode("utf-8")
            return content[:10000]
        except Exception:
            return ""


class KnowledgeDeleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        knowledge = get_object_or_404(Knowledge, pk=pk, user=request.user)
        knowledge.delete()
        messages.success(request, "Knowledge deleted successfully.")
        return redirect("knowledge:list")
