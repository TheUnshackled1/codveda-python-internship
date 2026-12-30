from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import Profile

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


class TaskCrudAndRbacTests(TestCase):
    def setUp(self) -> None:
        self.alice = User.objects.create_user(username="alice", password="Password123!")
        self.bob = User.objects.create_user(username="bob", password="Password123!")
        self.admin = User.objects.create_superuser(
            username="admin", email="admin@example.com", password="Password123!"
        )
        self.alice_task = Task.objects.create(owner=self.alice, title="Alice Private Task")
        self.bob_task = Task.objects.create(owner=self.bob, title="Bob Private Task")

    def test_regular_user_crud_on_own_task(self) -> None:
        self.client.force_login(self.alice)
        list_resp = self.client.get(reverse("tasks:task_list"))
        self.assertContains(list_resp, "Alice Private Task")
        self.assertNotContains(list_resp, "Bob Private Task")

        create_resp = self.client.post(
            reverse("tasks:task_create"),
            {
                "title": "Alice New Task",
                "description": "Details",
                "priority": Task.Priority.HIGH,
                "status": Task.Status.PENDING,
            },
        )
        self.assertRedirects(create_resp, reverse("tasks:task_list"))
        created = Task.objects.get(title="Alice New Task")
        self.assertEqual(created.owner, self.alice)

        edit_resp = self.client.post(
            reverse("tasks:task_update", args=[created.pk]),
            {
                "title": "Alice Edited Task",
                "description": "Updated",
                "priority": Task.Priority.LOW,
                "status": Task.Status.PENDING,
            },
        )
        self.assertRedirects(edit_resp, reverse("tasks:task_list"))
        created.refresh_from_db()
        self.assertEqual(created.title, "Alice Edited Task")

        toggle_resp = self.client.post(reverse("tasks:task_toggle", args=[created.pk]))
        self.assertRedirects(toggle_resp, reverse("tasks:task_list"))
        created.refresh_from_db()
        self.assertEqual(created.status, Task.Status.COMPLETED)

        delete_resp = self.client.post(reverse("tasks:task_delete", args=[created.pk]))
        self.assertRedirects(delete_resp, reverse("tasks:task_list"))
        self.assertFalse(Task.objects.filter(pk=created.pk).exists())

    def test_regular_user_cannot_access_other_users_task_or_admin_dashboard(self) -> None:
        self.client.force_login(self.alice)
        self.assertEqual(
            self.client.get(reverse("tasks:task_update", args=[self.bob_task.pk])).status_code,
            403,
        )
        self.assertEqual(
            self.client.post(reverse("tasks:task_toggle", args=[self.bob_task.pk])).status_code,
            403,
        )
        self.assertEqual(
            self.client.post(reverse("tasks:task_delete", args=[self.bob_task.pk])).status_code,
            403,
        )
        self.assertEqual(self.client.get(reverse("tasks:admin_dashboard")).status_code, 403)
        self.assertTrue(Task.objects.filter(pk=self.bob_task.pk).exists())

    def test_admin_can_view_dashboard_and_manage_all_tasks(self) -> None:
        self.client.force_login(self.admin)
        dash_resp = self.client.get(reverse("tasks:admin_dashboard"))
        self.assertEqual(dash_resp.status_code, 200)
        self.assertContains(dash_resp, "Alice Private Task")
        self.assertContains(dash_resp, "Bob Private Task")

        toggle_resp = self.client.post(reverse("tasks:task_toggle", args=[self.bob_task.pk]))
        self.assertRedirects(toggle_resp, reverse("tasks:task_list"))
        self.bob_task.refresh_from_db()
        self.assertEqual(self.bob_task.status, Task.Status.COMPLETED)

        delete_resp = self.client.post(reverse("tasks:task_delete", args=[self.alice_task.pk]))
        self.assertRedirects(delete_resp, reverse("tasks:task_list"))
        self.assertFalse(Task.objects.filter(pk=self.alice_task.pk).exists())

    def test_profile_role_admin_grants_dashboard_access_without_superuser(self) -> None:
        role_admin = User.objects.create_user(username="manager", password="Password123!")
        role_admin.profile.role = Profile.Role.ADMIN
        role_admin.profile.save()
        self.client.force_login(role_admin)
        dash_resp = self.client.get(reverse("tasks:admin_dashboard"))
        self.assertEqual(dash_resp.status_code, 200)
        self.assertContains(dash_resp, "Alice Private Task")
