from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import admin_required
from accounts.models import is_admin_user

from .forms import TaskForm
from .models import Task

User = get_user_model()


def _get_authorized_task(user, pk: int) -> Task:
    task = get_object_or_404(Task, pk=pk)
    if not (is_admin_user(user) or task.owner_id == user.id):
        raise PermissionDenied("You do not have permission to access this task.")
    return task


def _task_counts(queryset) -> dict[str, int]:
    total = queryset.count()
    completed = queryset.filter(status=Task.Status.COMPLETED).count()
    return {
        "total": total,
        "completed": completed,
        "pending": total - completed,
    }


@login_required
def task_list(request):
    admin_flag = is_admin_user(request.user)
    base_qs = (
        Task.objects.select_related("owner")
        if admin_flag
        else Task.objects.filter(owner=request.user).select_related("owner")
    )
    status_filter = request.GET.get("status", "all")
    tasks = (
        base_qs.filter(status=status_filter)
        if status_filter in (Task.Status.PENDING, Task.Status.COMPLETED)
        else base_qs
    )
    return render(
        request,
        "tasks/task_list.html",
        {
            "tasks": tasks,
            "is_admin": admin_flag,
            "status_filter": status_filter,
            "counts": _task_counts(base_qs),
        },
    )


@login_required
def task_create(request):
    form = TaskForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        task = form.save(commit=False)
        task.owner = request.user
        task.save()
        messages.success(request, f"Task '{task.title}' created.")
        return redirect("tasks:task_list")
    return render(
        request,
        "tasks/task_form.html",
        {"form": form, "page_title": "Create Task", "submit_label": "Create Task"},
    )


@login_required
def task_update(request, pk: int):
    task = _get_authorized_task(request.user, pk)
    form = TaskForm(request.POST or None, instance=task)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Task '{task.title}' updated.")
        return redirect("tasks:task_list")
    return render(
        request,
        "tasks/task_form.html",
        {"form": form, "task": task, "page_title": "Edit Task", "submit_label": "Save Changes"},
    )


@login_required
@require_POST
def task_toggle(request, pk: int):
    task = _get_authorized_task(request.user, pk)
    task.status = (
        Task.Status.PENDING
        if task.status == Task.Status.COMPLETED
        else Task.Status.COMPLETED
    )
    task.save(update_fields=["status", "updated_at"])
    messages.info(request, f"Task '{task.title}' marked as {task.get_status_display()}.")
    return redirect(request.POST.get("next") or "tasks:task_list")


@login_required
def task_delete(request, pk: int):
    task = _get_authorized_task(request.user, pk)
    if request.method == "POST":
        title = task.title
        task.delete()
        messages.warning(request, f"Task '{title}' deleted.")
        return redirect("tasks:task_list")
    return render(request, "tasks/task_confirm_delete.html", {"task": task})


@admin_required
def admin_dashboard(request):
    all_tasks = Task.objects.select_related("owner")
    users = User.objects.select_related("profile").annotate(task_count=Count("tasks")).order_by("username")
    return render(
        request,
        "tasks/admin_dashboard.html",
        {
            "tasks": all_tasks,
            "users": users,
            "counts": _task_counts(all_tasks),
            "user_count": users.count(),
        },
    )
