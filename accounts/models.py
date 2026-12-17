from django.contrib.auth.models import AbstractUser, Group
from django.db import models


class User(AbstractUser):
    ROLE_ADMIN = 'ADMIN'
    ROLE_SALES = 'SALES'
    ROLE_HR = 'HR'
    ROLE_CHOICES = [
        (ROLE_ADMIN, 'ADMIN'),
        (ROLE_SALES, 'SALES'),
        (ROLE_HR, 'HR'),
    ]

    class Meta:
        db_table = 'cbs_users'

    def set_role(self, role_name):
        """Assign ADMIN, SALES, or HR role using existing auth fields and Django Groups."""
        if role_name == self.ROLE_ADMIN:
            self.is_superuser = True
            self.is_staff = True
            self.save(update_fields=['is_superuser', 'is_staff'])
            self.groups.clear()
            return

        if self.is_superuser or self.is_staff:
            self.is_superuser = False
            self.is_staff = False
            self.save(update_fields=['is_superuser', 'is_staff'])

        target_role = role_name if role_name in (self.ROLE_SALES, self.ROLE_HR) else self.ROLE_SALES
        group, _ = Group.objects.get_or_create(name=target_role)
        other_roles = [r for r in (self.ROLE_SALES, self.ROLE_HR) if r != target_role]
        self.groups.remove(*Group.objects.filter(name__in=other_roles))
        self.groups.add(group)

    @property
    def effective_role(self):
        if self.is_superuser:
            return self.ROLE_ADMIN
        if self.pk:
            group_names = set(self.groups.values_list('name', flat=True))
            if self.ROLE_HR in group_names:
                return self.ROLE_HR
            if self.ROLE_SALES in group_names:
                return self.ROLE_SALES
        return self.ROLE_SALES

    @property
    def is_admin_role(self):
        return self.effective_role == self.ROLE_ADMIN

    @property
    def is_sales_role(self):
        return self.effective_role == self.ROLE_SALES

    @property
    def is_hr_role(self):
        return self.effective_role == self.ROLE_HR
