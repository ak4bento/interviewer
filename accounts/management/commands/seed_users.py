import string
import random
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = "Seed admin and test user accounts"

    def handle(self, *args, **kwargs):
        admin_username = "admin"
        admin_password = "dcc12fmik3kaj"
        admin_email = "admin@interviewer.local"

        if not User.objects.filter(username=admin_username).exists():
            User.objects.create_superuser(
                username=admin_username,
                email=admin_email,
                password=admin_password,
            )
            self.stdout.write(
                self.style.SUCCESS(f"Admin user '{admin_username}' created")
            )
        else:
            admin = User.objects.get(username=admin_username)
            admin.set_password(admin_password)
            admin.save()
            self.stdout.write(
                self.style.SUCCESS(f"Admin user '{admin_username}' password updated")
            )

        user_password = "R4nd0m4z3r"
        random_usernames = []

        for i in range(5):
            username = f"user_{self._random_string(6)}"
            email = f"{username}@interviewer.local"

            if not User.objects.filter(username=username).exists():
                User.objects.create_user(
                    username=username,
                    email=email,
                    password=user_password,
                )
                random_usernames.append(username)
                self.stdout.write(self.style.SUCCESS(f"User '{username}' created"))
            else:
                random_usernames.append(username)
                self.stdout.write(
                    self.style.WARNING(f"User '{username}' already exists")
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"\nAll users created. Password for all users: {user_password}"
            )
        )
        self.stdout.write(
            self.style.SUCCESS(f"Usernames: {', '.join(random_usernames)}")
        )

    def _random_string(self, length):
        chars = string.ascii_lowercase + string.digits
        return "".join(random.choice(chars) for _ in range(length))
