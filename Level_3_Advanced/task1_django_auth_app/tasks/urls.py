from django.urls import path

from .views import (
    admin_dashboard,
    task_create,
    task_delete,
    task_list,
    task_toggle,
    task_update,
)

app_name = "tasks"

urlpatterns = [
    path("", task_list, name="task_list"),
    path("create/", task_create, name="task_create"),
    path("<int:pk>/edit/", task_update, name="task_update"),
    path("<int:pk>/toggle/", task_toggle, name="task_toggle"),
    path("<int:pk>/delete/", task_delete, name="task_delete"),
    path("admin-dashboard/", admin_dashboard, name="admin_dashboard"),
]
