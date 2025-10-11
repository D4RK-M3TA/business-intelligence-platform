from django.core.management.base import BaseCommand
from django.db import transaction
from sales.models import Sale


class Command(BaseCommand):
    help = 'Backfill sale_id for Sale records where it is missing'

    def handle(self, *args, **options):
        updated = 0
        with transaction.atomic():
            for sale in Sale.objects.filter(sale_id__isnull=True) | Sale.objects.filter(sale_id=''):
                # Trigger model save logic to generate sale_id
                sale.save(update_fields=[])  # run save() to generate and persist sale_id
                updated += 1

        self.stdout.write(self.style.SUCCESS(f'Backfilled sale_id for {updated} sales'))


