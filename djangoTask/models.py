from django.db import models
from django.utils import timezone

class Product(models.Model):
    reference = models.CharField(max_length=100, unique=True)
    weight_kg = models.DecimalField(max_digits=6, decimal_places=2)
    category = models.CharField(max_length=100)
    manufacturing_date = models.DateField()

class House(models.Model):
    energy_rating = models.CharField(max_length=2)
    nb_rooms = models.SmallIntegerField()
    has_garden = models.BooleanField(default=False)

class Foundation(models.Model):
    depth_cm = models.IntegerField()
    material = models.CharField(max_length=100)
    is_certified = models.BooleanField(default=False)

class Task(models.Model):
    TASK_TYPES = (
        ("installation", "InstallationTask"),
        ("maintenance", "MaintenanceTask"),
        ("quality_check", "QualityCheckTask"),
        ("logistic", "LogisticTask"),
        ("audit", "AuditTask"),
    )

    id = models.BigAutoField(primary_key=True)
    created_at = models.DateTimeField(auto_now_add=True)
    type = models.CharField(max_length=32, choices=TASK_TYPES, db_index=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="tasks", db_index=True)
    house = models.ForeignKey(House, on_delete=models.CASCADE, null=True, blank=True, related_name="tasks", db_index=True)
    foundation = models.ForeignKey(Foundation, on_delete=models.CASCADE, null=True, blank=True, related_name="tasks", db_index=True)

    installer_name = models.CharField(max_length=255, null=True, blank=True)
    scheduled_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=50, null=True, blank=True)

    last_maintenance_date = models.DateField(null=True, blank=True)
    issue_reported = models.TextField(null=True, blank=True)
    priority = models.IntegerField(null=True, blank=True)

    inspection_result = models.CharField(max_length=10, null=True, blank=True)
    test_date = models.DateField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)

    warehouse_location = models.CharField(max_length=255, null=True, blank=True)
    shipping_reference = models.CharField(max_length=255, null=True, blank=True)
    planned_shipping_date = models.DateField(null=True, blank=True)
    quantity = models.IntegerField(null=True, blank=True)

    auditor_name = models.CharField(max_length=255, null=True, blank=True)
    audit_comment = models.TextField(null=True, blank=True)
    audit_date = models.DateField(null=True, blank=True)

    @property
    def key_date(self):
        return (
            self.scheduled_date
            or self.last_maintenance_date
            or self.test_date
            or self.planned_shipping_date
            or self.audit_date
        )
    class Meta:
        indexes = [
            models.Index(fields=["type"]),
            models.Index(fields=["product"]),
            models.Index(fields=["house"]),
            models.Index(fields=["foundation"]),
            models.Index(fields=["type", "product"]),
        ]
