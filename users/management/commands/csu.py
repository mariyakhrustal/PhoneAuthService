from django.core.management import BaseCommand

from users.models import User


class Command(BaseCommand):
    def handle(self, *args, **options):
        user = User.objects.create(phone="+97075053311")
        user.is_staff = True
        user.is_active = True
        user.is_superuser = True
        user.set_password("123qwe")
        user.save()
