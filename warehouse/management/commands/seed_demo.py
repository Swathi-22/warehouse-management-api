import os
from datetime import timedelta
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.utils import timezone
from warehouse.models import Location
from pallets.models import Pallet
from shuttle.models import Shuttle
from dashboard.models import DailyWarehouseHistory

class Command(BaseCommand):
    help = "Idempotently create the WMS demo users, warehouse, shuttle and sample history."

    def handle(self, *args, **options):
        User = get_user_model()
        specs = [
            ("ADMIN", "EVAL_ADMIN_USERNAME", "EVAL_ADMIN_PASSWORD", "demo_admin"),
            ("AUDITOR", "EVAL_AUDITOR_USERNAME", "EVAL_AUDITOR_PASSWORD", "demo_auditor"),
            ("TECHNICIAN", "EVAL_TECHNICIAN_USERNAME", "EVAL_TECHNICIAN_PASSWORD", "demo_technician"),
        ]
        for role, user_env, pass_env, fallback in specs:
            username = os.getenv(user_env, fallback)
            password = os.getenv(pass_env)
            if not password:
                raise CommandError(f"Set {pass_env} to a disposable local password before running seed_demo.")
            if len(password) < 12 or len(password) > 128 or any(ch.isspace() for ch in password):
                raise CommandError(f"{pass_env} must be 12–128 characters and contain no whitespace.")
            user, created = User.objects.get_or_create(username=username, defaults={"role": role})
            user.role = role
            user.is_active = True
            user.set_password(password)
            user.save()
            self.stdout.write(f"{'Created' if created else 'Updated'} {role} account: {username}")

        for row in range(1, 6):
            for col in "ABCDE":
                code = f"{col}{row}"
                Location.objects.get_or_create(code=code, defaults={
                    "kind": Location.Kind.TRANSFER if code == "A1" else Location.Kind.STORAGE
                })
        # Repair kind if the database was partially seeded.
        Location.objects.filter(code="A1").update(kind=Location.Kind.TRANSFER)
        Location.objects.exclude(code="A1").update(kind=Location.Kind.STORAGE)

        Shuttle.objects.get_or_create(shuttle_id="SH-001", defaults={"status": "AVAILABLE", "battery_percentage": 87})

        # Add sample active pallets only when none exist, preserving real/demo data on reruns.
        if not Pallet.objects.filter(status=Pallet.Status.ACTIVE).exists():
            for index, code in enumerate(["B1", "C2", "D3", "E4"], start=1):
                Pallet.objects.get_or_create(
                    pallet_number=f"PAL-{index:03d}",
                    defaults={"barcode": f"BC-{index:05d}", "product_name": ["Steel Rod", "Steel Coil", "Casting Part", "Fastener"][index-1],
                              "quantity": index * 100, "status": Pallet.Status.ACTIVE,
                              "location": Location.objects.get(code=code)}
                )

        today = timezone.localdate()
        for offset in range(6, -1, -1):
            day = today - timedelta(days=offset)
            occupied = min(24, max(0, 8 + (6 - offset)))
            DailyWarehouseHistory.objects.get_or_create(
                date=day, defaults={"occupied_count": occupied, "free_count": 24 - occupied, "is_sample": True}
            )
        self.stdout.write(self.style.SUCCESS("WMS demo data is ready."))
