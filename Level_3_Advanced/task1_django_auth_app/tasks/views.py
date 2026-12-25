from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from accounts.models import is_admin_user


@login_required
def task_list(request):
    return render(
        request,
        "tasks/task_list.html",
        {"is_admin": is_admin_user(request.user)},
    )
