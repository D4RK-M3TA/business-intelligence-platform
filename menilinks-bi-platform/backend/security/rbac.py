"""
Role-Based Access Control (RBAC) System
Comprehensive permission management for Menilinks BI Platform
"""

from django.contrib.auth.models import User, Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.core.exceptions import PermissionDenied
from rest_framework.permissions import BasePermission
from rest_framework.exceptions import PermissionDenied as DRFPermissionDenied
from .models import Role, UserRole, ResourcePermission
import logging

logger = logging.getLogger(__name__)


class RBACManager:
    """
    RBAC management utilities
    """
    
    @staticmethod
    def create_default_roles():
        """
        Create default roles for the system
        """
        roles_data = [
            {
                'name': 'Super Admin',
                'description': 'Full system access with all permissions',
                'permissions': ['*']  # All permissions
            },
            {
                'name': 'Admin',
                'description': 'Administrative access to most system features',
                'permissions': [
                    'view_dashboard', 'view_analytics', 'view_reports',
                    'create_reports', 'update_reports', 'delete_reports',
                    'view_users', 'create_users', 'update_users',
                    'view_audit', 'view_settings', 'update_settings'
                ]
            },
            {
                'name': 'Analyst',
                'description': 'Access to analytics and reporting features',
                'permissions': [
                    'view_dashboard', 'view_analytics', 'view_reports',
                    'create_reports', 'export_data'
                ]
            },
            {
                'name': 'Data Manager',
                'description': 'Access to data ingestion and management',
                'permissions': [
                    'view_dashboard', 'view_data_ingestion', 'create_data_ingestion',
                    'update_data_ingestion', 'import_data', 'export_data'
                ]
            },
            {
                'name': 'Viewer',
                'description': 'Read-only access to dashboards and reports',
                'permissions': [
                    'view_dashboard', 'view_analytics', 'view_reports'
                ]
            },
            {
                'name': 'ML Engineer',
                'description': 'Access to ML models and analytics',
                'permissions': [
                    'view_dashboard', 'view_analytics', 'view_ml_models',
                    'create_ml_models', 'update_ml_models', 'view_reports'
                ]
            }
        ]
        
        for role_data in roles_data:
            role, created = Role.objects.get_or_create(
                name=role_data['name'],
                defaults={'description': role_data['description']}
            )
            
            if created:
                # Assign permissions
                if role_data['permissions'] == ['*']:
                    # Super Admin gets all permissions
                    role.permissions.set(Permission.objects.all())
                else:
                    # Assign specific permissions
                    permissions = Permission.objects.filter(
                        codename__in=role_data['permissions']
                    )
                    role.permissions.set(permissions)
                
                logger.info(f"Created role: {role.name}")
    
    @staticmethod
    def assign_role_to_user(user, role_name, assigned_by=None, expires_at=None):
        """
        Assign role to user
        """
        try:
            role = Role.objects.get(name=role_name, is_active=True)
            user_role, created = UserRole.objects.get_or_create(
                user=user,
                role=role,
                defaults={
                    'assigned_by': assigned_by,
                    'expires_at': expires_at
                }
            )
            
            if created:
                logger.info(f"Assigned role {role_name} to user {user.username}")
            else:
                logger.info(f"User {user.username} already has role {role_name}")
            
            return user_role
            
        except Role.DoesNotExist:
            logger.error(f"Role {role_name} does not exist")
            return None
    
    @staticmethod
    def remove_role_from_user(user, role_name):
        """
        Remove role from user
        """
        try:
            role = Role.objects.get(name=role_name)
            user_role = UserRole.objects.get(user=user, role=role)
            user_role.delete()
            logger.info(f"Removed role {role_name} from user {user.username}")
            return True
            
        except (Role.DoesNotExist, UserRole.DoesNotExist):
            logger.error(f"Role {role_name} not found for user {user.username}")
            return False
    
    @staticmethod
    def get_user_roles(user):
        """
        Get all active roles for user
        """
        from django.utils import timezone
        
        user_roles = UserRole.objects.filter(
            user=user,
            is_active=True
        ).filter(
            models.Q(expires_at__isnull=True) | models.Q(expires_at__gt=timezone.now())
        ).select_related('role')
        
        return [user_role.role for user_role in user_roles]
    
    @staticmethod
    def get_user_permissions(user):
        """
        Get all permissions for user (including role permissions)
        """
        permissions = set()
        
        # Get permissions from user's roles
        user_roles = RBACManager.get_user_roles(user)
        for role in user_roles:
            permissions.update(role.permissions.all())
        
        # Get direct user permissions
        permissions.update(user.user_permissions.all())
        
        # Get group permissions
        permissions.update(user.get_group_permissions())
        
        return permissions
    
    @staticmethod
    def has_permission(user, permission_codename):
        """
        Check if user has specific permission
        """
        if user.is_superuser:
            return True
        
        user_permissions = RBACManager.get_user_permissions(user)
        return any(perm.codename == permission_codename for perm in user_permissions)
    
    @staticmethod
    def has_resource_permission(user, resource_type, permission_type, resource_id=None):
        """
        Check if user has permission for specific resource
        """
        if user.is_superuser:
            return True
        
        user_roles = RBACManager.get_user_roles(user)
        
        for role in user_roles:
            # Check resource-specific permissions
            resource_perms = ResourcePermission.objects.filter(
                role=role,
                resource_type=resource_type,
                permission_type=permission_type
            )
            
            if resource_id:
                # Check for specific resource permission
                specific_perm = resource_perms.filter(resource_id=resource_id).first()
                if specific_perm:
                    return True
            
            # Check for general resource permission
            general_perm = resource_perms.filter(resource_id='').first()
            if general_perm:
                return True
        
        return False


class RBACPermission(BasePermission):
    """
    Custom permission class for RBAC
    """
    
    def has_permission(self, request, view):
        """
        Check if user has permission for the view
        """
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Superuser has all permissions
        if request.user.is_superuser:
            return True
        
        # Get required permissions from view
        required_permissions = getattr(view, 'required_permissions', [])
        if not required_permissions:
            return True
        
        # Check if user has any of the required permissions
        user_permissions = RBACManager.get_user_permissions(request.user)
        user_permission_codenames = {perm.codename for perm in user_permissions}
        
        return any(perm in user_permission_codenames for perm in required_permissions)
    
    def has_object_permission(self, request, view, obj):
        """
        Check object-level permissions
        """
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Superuser has all permissions
        if request.user.is_superuser:
            return True
        
        # Get resource type from view
        resource_type = getattr(view, 'resource_type', None)
        if not resource_type:
            return True
        
        # Check resource-specific permission
        permission_type = self._get_permission_type(request.method)
        resource_id = str(obj.id) if hasattr(obj, 'id') else None
        
        return RBACManager.has_resource_permission(
            request.user, resource_type, permission_type, resource_id
        )
    
    def _get_permission_type(self, method):
        """
        Map HTTP method to permission type
        """
        method_map = {
            'GET': 'view',
            'POST': 'create',
            'PUT': 'update',
            'PATCH': 'update',
            'DELETE': 'delete',
        }
        return method_map.get(method.upper(), 'view')


class DataAccessPermission(BasePermission):
    """
    Data access permission based on sensitivity
    """
    
    def has_permission(self, request, view):
        """
        Check data access permissions
        """
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Superuser has all permissions
        if request.user.is_superuser:
            return True
        
        # Check data sensitivity level
        data_sensitivity = getattr(view, 'data_sensitivity', 'internal')
        
        if data_sensitivity == 'public':
            return True
        elif data_sensitivity == 'internal':
            return request.user.is_authenticated
        elif data_sensitivity == 'confidential':
            return RBACManager.has_permission(request.user, 'view_confidential_data')
        elif data_sensitivity == 'restricted':
            return RBACManager.has_permission(request.user, 'view_restricted_data')
        
        return False


def require_permission(permission_codename):
    """
    Decorator to require specific permission
    """
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if not RBACManager.has_permission(request.user, permission_codename):
                raise PermissionDenied(f"Permission required: {permission_codename}")
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def require_resource_permission(resource_type, permission_type):
    """
    Decorator to require resource-specific permission
    """
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if not RBACManager.has_resource_permission(request.user, resource_type, permission_type):
                raise PermissionDenied(f"Resource permission required: {resource_type}:{permission_type}")
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
