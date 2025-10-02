from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from mfa.models import MFASettings


class Command(BaseCommand):
    help = 'Enable 2FA for a user'

    def add_arguments(self, parser):
        parser.add_argument('username_or_email', type=str, help='Username or email of the user')

    def handle(self, *args, **options):
        username_or_email = options['username_or_email']
        
        try:
            # Try to find user by username first
            if '@' in username_or_email:
                user = User.objects.get(email=username_or_email)
            else:
                user = User.objects.get(username=username_or_email)
            
            # Create or update MFA settings
            mfa_settings, created = MFASettings.objects.get_or_create(user=user)
            mfa_settings.is_enabled = True
            mfa_settings.save()
            
            self.stdout.write(
                self.style.SUCCESS(f'✅ 2FA enabled for user: {user.username} ({user.email})')
            )
            
        except User.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'❌ User not found: {username_or_email}')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Error: {e}')
            )


















