
from django.db import models


class Branch(models.Model):
    branch_code = models.CharField(
        max_length=20,
        unique=True
    )

    name = models.CharField(
        max_length=150,
        unique=True
    )

    address = models.TextField(
        blank=True
    )

    city = models.CharField(
        max_length=100,
        default="Lucknow"
    )

    state = models.CharField(
        max_length=100,
        default="Uttar Pradesh"
    )

    postal_code = models.CharField(
        max_length=10,
        blank=True
    )

    phone = models.CharField(
        max_length=20,
        blank=True
    )

    email = models.EmailField(
        blank=True
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        verbose_name = "Library Branch"
        verbose_name_plural = "Library Branches"
        ordering = ["name"]

    def __str__(self):
        return f"{self.branch_code} - {self.name}"

