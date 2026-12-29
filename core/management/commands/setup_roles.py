from django.core.management.base import BaseCommand
from aqua_care_pro.roles import create_roles


class Command(BaseCommand):
    help = "Create or refresh the Cashier / Technician / Accountant groups."

    def handle(self, *args, **options):
        create_roles()
        self.stdout.write(self.style.SUCCESS("Roles configured."))