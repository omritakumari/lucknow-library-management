
from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.db.models import F, Q
from django.utils import timezone

from apps.branches.models import Branch


class MembershipPlan(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    description = models.TextField(blank=True)

    membership_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )

    duration_days = models.PositiveIntegerField(
        default=365,
        validators=[MinValueValidator(1)]
    )

    max_books_allowed = models.PositiveSmallIntegerField(
        default=3
    )

    loan_period_days = models.PositiveSmallIntegerField(
        default=14
    )

    fine_cap = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=500,
        validators=[MinValueValidator(0)]
    )

    renewal_allowed = models.BooleanField(default=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Member(models.Model):

    class Gender(models.TextChoices):
        MALE = "MALE", "Male"
        FEMALE = "FEMALE", "Female"
        OTHER = "OTHER", "Other"
        PREFER_NOT_TO_SAY = "NOT_SAY", "Prefer not to say"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"
        SUSPENDED = "SUSPENDED", "Suspended"

    member_code = models.CharField(
        max_length=30,
        unique=True
    )

    full_name = models.CharField(max_length=150)

    email = models.EmailField(blank=True)

    phone = models.CharField(max_length=20)

    gender = models.CharField(
        max_length=10,
        choices=Gender.choices,
        blank=True
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True
    )

    address = models.TextField(blank=True)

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

    registration_branch = models.ForeignKey(
        Branch,
        on_delete=models.PROTECT,
        related_name="registered_members"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE
    )

    joined_at = models.DateField(
        default=timezone.localdate
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["full_name"]
        indexes = [
            models.Index(fields=["member_code"]),
            models.Index(fields=["full_name"]),
            models.Index(fields=["phone"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"{self.member_code} - {self.full_name}"


class Membership(models.Model):

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        EXPIRED = "EXPIRED", "Expired"
        SUSPENDED = "SUSPENDED", "Suspended"
        CANCELLED = "CANCELLED", "Cancelled"

    membership_number = models.CharField(
        max_length=30,
        unique=True
    )

    member = models.ForeignKey(
        Member,
        on_delete=models.PROTECT,
        related_name="memberships"
    )

    plan = models.ForeignKey(
        MembershipPlan,
        on_delete=models.PROTECT,
        related_name="memberships"
    )

    branch = models.ForeignKey(
        Branch,
        on_delete=models.PROTECT,
        related_name="memberships"
    )

    start_date = models.DateField(
        default=timezone.localdate
    )

    end_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE
    )

    amount_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-start_date"]
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__gte=F("start_date")),
                name="membership_end_after_start"
            )
        ]
        indexes = [
            models.Index(fields=["member", "status"]),
            models.Index(fields=["end_date", "status"]),
        ]

    def clean(self):
        super().clean()

        if self.start_date and self.end_date:
            if self.end_date < self.start_date:
                raise ValidationError({
                    "end_date": "End date cannot be before start date."
                })

    def __str__(self):
        return self.membership_number


class MembershipRenewal(models.Model):

    membership = models.ForeignKey(
        Membership,
        on_delete=models.PROTECT,
        related_name="renewal_history"
    )

    previous_end_date = models.DateField()

    new_start_date = models.DateField()

    new_end_date = models.DateField()

    amount_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    renewed_at = models.DateTimeField(auto_now_add=True)

    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ["-renewed_at"]
        indexes = [
            models.Index(fields=["membership", "renewed_at"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(new_end_date__gte=F("new_start_date")),
                name="renewal_end_after_start"
            )
        ]

    def __str__(self):
        return (
            f"{self.membership.membership_number} "
            f"- Renewal on {self.renewed_at.date()}"
        )
