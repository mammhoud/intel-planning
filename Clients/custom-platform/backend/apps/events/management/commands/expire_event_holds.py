"""Cancel registrations whose promoted-waitlist seat hold has expired."""

from django.core.management.base import BaseCommand

from apps.events.services import expire_holds


class Command(BaseCommand):
    help = "Cancel pending registrations whose seat hold has expired."

    def handle(self, *args, **options):
        count = expire_holds()
        self.stdout.write(self.style.SUCCESS(f"Expired {count} seat hold(s)."))
