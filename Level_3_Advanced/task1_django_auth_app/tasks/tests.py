from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Task

User = get_user_model()


class TaskModelTests(TestCase):
    def test_task_defaults_and_owner_relationship(self) -> None:
        user = User.objects.create_user(username="bob", password="Password123!")
        task = Task.objects.create(owner=user, title="Finish Codveda Level 3")
        self.assertEqual(task.status, Task.Status.PENDING)
        self.assertEqual(task.priority, Task.Priority.MEDIUM)
        self.assertEqual(user.tasks.count(), 1)
        self.assertEqual(str(task), "Finish Codveda Level 3 (Pending)")
