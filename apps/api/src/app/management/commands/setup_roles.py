from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    # Create roles
    admin_group, created = Group.objects.get_or_create(name="Admin")
    perfumer_group, created = Group.objects.get_or_create(name="Perfumer")
    tester_group, created = Group.objects.get_or_create(name="Tester")

    # Create permissions
    catalog_permission, _ = Permission.objects.get_or_create(name="can_see_catalog")
    supply_permission, _ = Permission.objects.get_or_create(name="can_manage_supply")
    formula_permission, _ = Permission.objects.get_or_create(name="can_manage_formulas")
    admin_permission, _ = Permission.objects.get_or_create(name="can_manage_users")
    sample_permission, _ = Permission.objects.get_or_create(name="can_see_samples")
    product_permission, _ = Permission.objects.get_or_create(name="can_manage_products")

    # Add permissions to groups
    tester_group.permissions.add(sample_permission)
    perfumer_group.permissions.add(catalog_permission, formula_permission)
    admin_group.permissions.add(
        catalog_permission,
        admin_permission,
        sample_permission,
        formula_permission,
        product_permission,
    )
