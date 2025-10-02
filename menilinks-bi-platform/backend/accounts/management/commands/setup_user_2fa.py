#!/usr/bin/env python3
"""
Management command to setup 2FA for users
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db import transaction
from mfa.models import MFASettings
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Setup 2FA for users - create MFA settings and enable 2FA'

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            type=str,
            help='Username of the user to setup 2FA for',
        )
        parser.add_argument(
            '--email',
            type=str,
            help='Email of the user to setup 2FA for',
        )
        parser.add_argument(
            '--all-users',
            action='store_true',
            help='Setup 2FA for all non-superuser users',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force setup even if 2FA is already configured',
        )

    def handle(self, *args, **options):
        username = options.get('username')
        email = options.get('email')
        all_users = options.get('all_users', False)
        force = options.get('force', False)
        
        if not any([username, email, all_users]):
            self.stdout.write(
                self.style.ERROR('Please specify --username, --email, or --all-users')
            )
            return
        
        if all_users:
            self.setup_all_users(force)
        else:
            self.setup_single_user(username, email, force)
    
    def setup_single_user(self, username=None, email=None, force=False):
        """Setup 2FA for a single user"""
        try:
            # Find user
            if email:
                user = User.objects.get(email=email)
            elif username:
                user = User.objects.get(username=username)
            else:
                self.stdout.write(self.style.ERROR('Username or email is required'))
                return
            
            self.setup_user_2fa(user, force)
            
        except User.DoesNotExist:
            identifier = email or username
            self.stdout.write(
                self.style.ERROR(f'User not found: {identifier}')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error setting up 2FA: {str(e)}')
            )
    
    def setup_all_users(self, force=False):
        """Setup 2FA for all non-superuser users"""
        users = User.objects.filter(is_superuser=False, is_active=True)
        
        self.stdout.write(f'Found {users.count()} non-superuser users')
        
        success_count = 0
        skip_count = 0
        error_count = 0
        
        for user in users:
            try:
                result = self.setup_user_2fa(user, force, verbose=False)
                if result == 'success':
                    success_count += 1
                elif result == 'skipped':
                    skip_count += 1
                else:
                    error_count += 1
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error with user {user.username}: {str(e)}')
                )
                error_count += 1
        
        # Summary
        self.stdout.write('\n' + '='*50)
        self.stdout.write(f'2FA Setup Summary:')
        self.stdout.write(f'  Successfully setup: {success_count}')
        self.stdout.write(f'  Skipped: {skip_count}')
        self.stdout.write(f'  Errors: {error_count}')
        self.stdout.write(f'  Total users: {users.count()}')
        
        if success_count > 0:
            self.stdout.write(
                self.style.SUCCESS(f'\n✓ 2FA setup completed for {success_count} users!')
            )
    
    def setup_user_2fa(self, user, force=False, verbose=True):
        """Setup 2FA for a specific user"""
        try:
            # Check if MFA settings already exist
            mfa_settings, created = MFASettings.objects.get_or_create(user=user)
            
            if not created and not force:
                if verbose:
                    self.stdout.write(
                        self.style.WARNING(
                            f'2FA already configured for {user.username}. Use --force to reconfigure.'
                        )
                    )
                return 'skipped'
            
            # Setup MFA
            with transaction.atomic():
                mfa_settings.is_enabled = True
                mfa_settings.generate_secret_key()
                mfa_settings.generate_backup_codes()
                mfa_settings.save()
            
            if verbose:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✅ 2FA setup completed for {user.username} ({user.email})'
                    )
                )
                self.stdout.write(f'   - Secret key generated')
                self.stdout.write(f'   - Backup codes generated')
                self.stdout.write(f'   - 2FA enabled')
            
            return 'success'
            
        except Exception as e:
            if verbose:
                self.stdout.write(
                    self.style.ERROR(f'❌ Error setting up 2FA for {user.username}: {str(e)}')
                )
            return 'error'
















