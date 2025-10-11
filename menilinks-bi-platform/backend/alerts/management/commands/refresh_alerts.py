"""
Management command to refresh alerts with current data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from alerts.services import AlertGenerationService
from alerts.models import Alert


class Command(BaseCommand):
    help = 'Refresh alerts with current data and remove outdated alerts'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear-old',
            action='store_true',
            help='Clear alerts older than 7 days',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force regeneration of all alerts',
        )

    def handle(self, *args, **options):
        self.stdout.write('Starting alert refresh...')
        
        # Clear old alerts if requested
        if options['clear_old']:
            old_alerts = Alert.objects.filter(
                triggered_at__lt=timezone.now() - timedelta(days=7)
            )
            count = old_alerts.count()
            old_alerts.delete()
            self.stdout.write(f'Cleared {count} old alerts')
        
        # Generate new alerts
        service = AlertGenerationService()
        alerts_data = service.generate_business_alerts()
        
        if options['force']:
            # Clear all existing alerts
            Alert.objects.all().delete()
            self.stdout.write('Cleared all existing alerts')
        
        # Create new alert instances
        created_alerts = service.create_alert_instances(alerts_data)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully generated {len(created_alerts)} new alerts'
            )
        )
        
        # Show summary
        total_alerts = Alert.objects.count()
        active_alerts = Alert.objects.filter(status='active').count()
        
        self.stdout.write(f'Total alerts in system: {total_alerts}')
        self.stdout.write(f'Active alerts: {active_alerts}')
        
        # Show recent alerts
        recent_alerts = Alert.objects.filter(
            triggered_at__gte=timezone.now() - timedelta(hours=24)
        ).order_by('-triggered_at')[:5]
        
        if recent_alerts:
            self.stdout.write('\nRecent alerts:')
            for alert in recent_alerts:
                self.stdout.write(
                    f'  - {alert.title} ({alert.severity}) - {alert.triggered_at.strftime("%Y-%m-%d %H:%M")}'
                )

