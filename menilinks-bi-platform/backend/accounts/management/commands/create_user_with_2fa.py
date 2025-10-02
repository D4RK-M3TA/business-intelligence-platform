"""
Django management command to create users with 2FA enabled
"""
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from django.db import transaction
from accounts.models import UserProfile
from mfa.models import MFASettings
import getpass


class Command(BaseCommand):
    help = 'Create a new user with 2FA enabled'

    def add_arguments(self, parser):
        parser.add_argument('--username', type=str, required=True, help='Username for the new user')
        parser.add_argument('--email', type=str, required=True, help='Email for the new user')
        parser.add_argument('--first-name', type=str, help='First name for the new user')
        parser.add_argument('--last-name', type=str, help='Last name for the new user')
        parser.add_argument('--full-name', type=str, help='Full name for the new user')
        parser.add_argument('--department', type=str, help='Department for the new user')
        parser.add_argument('--employee-id', type=str, help='Employee ID for the new user')
        parser.add_argument('--phone', type=str, help='Phone number for the new user')
        parser.add_argument('--staff', action='store_true', help='Make user a staff member')
        parser.add_argument('--superuser', action='store_true', help='Make user a superuser')
        parser.add_argument('--enable-2fa', action='store_true', default=True, help='Enable 2FA for the user')
        parser.add_argument('--password', type=str, help='Password for the new user (will prompt if not provided)')

    def handle(self, *args, **options):
        username = options['username']
        email = options['email']
        first_name = options['first_name'] or ''
        last_name = options['last_name'] or ''
        full_name = options['full_name']
        department = options['department'] or ''
        employee_id = options['employee_id'] or ''
        phone = options['phone'] or ''
        is_staff = options['staff']
        is_superuser = options['superuser']
        enable_2fa = options['enable_2fa']
        password = options['password']

        # Check if user already exists
        if User.objects.filter(username=username).exists():
            raise CommandError(f'User with username "{username}" already exists.')
        
        if User.objects.filter(email=email).exists():
            raise CommandError(f'User with email "{email}" already exists.')

        # Handle full name if provided
        if full_name:
            name_parts = full_name.split(' ', 1)
            if len(name_parts) > 1:
                first_name = name_parts[0]
                last_name = name_parts[1]
            else:
                first_name = full_name

        # Get password if not provided
        if not password:
            password = getpass.getpass('Enter password: ')
            password_confirm = getpass.getpass('Confirm password: ')
            if password != password_confirm:
                raise CommandError('Passwords do not match.')

        try:
            with transaction.atomic():
                # Create user
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    is_staff=is_staff,
                    is_superuser=is_superuser,
                    is_active=True
                )

                # Create user profile
                profile = UserProfile.objects.create(
                    user=user,
                    department=department,
                    employee_id=employee_id,
                    phone_number=phone
                )

                # Enable 2FA if requested (skip only for superusers)
                if enable_2fa and not is_superuser:
                    mfa_settings = MFASettings.objects.create(
                        user=user,
                        is_enabled=True
                    )
                    mfa_settings.generate_secret_key()
                    mfa_settings.generate_backup_codes()
                elif enable_2fa and is_superuser:
                    self.stdout.write(
                        self.style.WARNING(
                            f'2FA skipped for superuser "{username}" (superusers bypass 2FA)'
                        )
                    )

                self.stdout.write(
                    self.style.SUCCESS(
                        f'Successfully created user "{username}" with email "{email}"'
                    )
                )

                if enable_2fa:
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'2FA has been enabled for user "{username}"'
                        )
                    )
                    self.stdout.write(
                        self.style.WARNING(
                            f'Backup codes have been generated. User should save them securely.'
                        )
                    )

                # Display user information
                self.stdout.write('\nUser Information:')
                self.stdout.write(f'  Username: {user.username}')
                self.stdout.write(f'  Email: {user.email}')
                self.stdout.write(f'  Full Name: {user.get_full_name()}')
                self.stdout.write(f'  Department: {profile.department}')
                self.stdout.write(f'  Employee ID: {profile.employee_id}')
                self.stdout.write(f'  Phone: {profile.phone_number}')
                self.stdout.write(f'  Staff: {user.is_staff}')
                self.stdout.write(f'  Superuser: {user.is_superuser}')
                self.stdout.write(f'  Active: {user.is_active}')
                self.stdout.write(f'  Date Joined: {user.date_joined}')

        except Exception as e:
            raise CommandError(f'Failed to create user: {str(e)}')
