
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.db.models import Q

from apps.books.models import BookCopy
from apps.members.models import Member, Membership
from apps.branches.models import Branch


class Loan(models.Model):

    class Status(models.TextChoices):
        ISSUED = "ISSUED", "Issued"
        RETURNED = "RETURNED", "Returned"
        OVERDUE = "OVERDUE", "Overdue"
        LOST = "LOST", "Lost"

    loan_number = models.CharField(max_length=30, unique=True)

    member = models.ForeignKey(
        Member,
        on_delete=models.PROTECT,
        related_name="loans",
    )
    membership = models.ForeignKey(
        Membership,
        on_delete=models.PROTECT,
        related_name="loans",
    )
    book_copy = models.ForeignKey(
        BookCopy,
        on_delete=models.PROTECT,
        related_name="loans",
    )
    branch = models.ForeignKey(
        Branch,
        on_delete=models.PROTECT,
        related_name="loans",
    )

    issue_date = models.DateField(default=timezone.localdate)
    due_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)
    renewal_count = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ISSUED,
    )
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-issue_date"]
        indexes = [
            models.Index(fields=["member", "status"]),
            models.Index(fields=["due_date", "status"]),
            models.Index(fields=["book_copy", "status"]),
        ]

    def clean(self):
        errors = {}

        if self.due_date and self.issue_date:
            if self.due_date < self.issue_date:
                errors["due_date"] = "Due date cannot be before issue date."

        if self.return_date and self.issue_date:
            if self.return_date < self.issue_date:
                errors["return_date"] = "Return date cannot be before issue date."

        if self.membership_id and self.member_id:
            if self.membership.member_id != self.member_id:
                errors["membership"] = (
                    "Selected membership does not belong to this member."
                )

        if errors:
            raise ValidationError(errors)

    @property
    def is_overdue(self):
        return (
            self.status in [self.Status.ISSUED, self.Status.OVERDUE]
            and self.due_date < timezone.localdate()
        )

    def __str__(self):
        return self.loan_number


class Reservation(models.Model):

    class Status(models.TextChoices):
        WAITING = "WAITING", "Waiting"
        READY = "READY", "Ready for Pickup"
        FULFILLED = "FULFILLED", "Fulfilled"
        CANCELLED = "CANCELLED", "Cancelled"
        EXPIRED = "EXPIRED", "Expired"

    book = models.ForeignKey(
        "books.Book",
        on_delete=models.PROTECT,
        related_name="reservations",
    )
    member = models.ForeignKey(
        "members.Member",
        on_delete=models.PROTECT,
        related_name="reservations",
    )
    branch = models.ForeignKey(
        "branches.Branch",
        on_delete=models.PROTECT,
        related_name="reservations",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.WAITING,
    )
    reserved_copy = models.ForeignKey(
        BookCopy,
        on_delete=models.PROTECT,
        related_name="held_reservations",
        null=True,
        blank=True,
    )
    requested_at = models.DateTimeField(auto_now_add=True)
    ready_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    fulfilled_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["requested_at", "id"]
        indexes = [
            models.Index(
                fields=["book", "branch", "status", "requested_at"],
                name="reservation_fifo_idx",
            ),
            models.Index(
                fields=["member", "status"],
                name="reservation_member_idx",
            ),
        ]

    def __str__(self):
        return f"{self.member.full_name} - {self.book.title} ({self.status})"

class LibraryHoliday(models.Model):
    name = models.CharField(max_length=150)
    holiday_date = models.DateField(unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["holiday_date"]
        verbose_name = "Library Holiday"
        verbose_name_plural = "Library Holidays"

    def __str__(self):
        return f"{self.name} - {self.holiday_date}"


class FineConfiguration(models.Model):
    daily_fine_amount = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=5.00,
    )
    grace_period_days = models.PositiveSmallIntegerField(default=0)
    exclude_holidays = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Fine Configuration"
        verbose_name_plural = "Fine Configuration"

    def __str__(self):
        return (
            f"Daily Fine: ₹{self.daily_fine_amount}, "
            f"Grace Period: {self.grace_period_days} days"
        )


class Fine(models.Model):

    class Status(models.TextChoices):
        UNPAID = "UNPAID", "Unpaid"
        PARTIAL = "PARTIAL", "Partially Paid"
        PAID = "PAID", "Paid"
        WAIVED = "WAIVED", "Waived"

    loan = models.OneToOneField(
        Loan,
        on_delete=models.PROTECT,
        related_name="fine",
    )
    member = models.ForeignKey(
        Member,
        on_delete=models.PROTECT,
        related_name="fines",
    )
    days_overdue = models.PositiveIntegerField(default=0)
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )
    paid_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.UNPAID,
    )
    assessed_at = models.DateTimeField(auto_now_add=True)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-assessed_at"]
        indexes = [
            models.Index(fields=["member", "status"]),
            models.Index(fields=["status", "assessed_at"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(total_amount__gte=0),
                name="fine_total_nonnegative",
            ),
            models.CheckConstraint(
                condition=models.Q(paid_amount__gte=0),
                name="fine_paid_nonnegative",
            ),
        ]

    @property
    def remaining_amount(self):
        return max(self.total_amount - self.paid_amount, 0)

    def __str__(self):
        return f"Fine #{self.pk} - {self.member.full_name}"


class FinePayment(models.Model):

    class PaymentMethod(models.TextChoices):
        CASH = "CASH", "Cash"
        UPI = "UPI", "UPI"
        CARD = "CARD", "Card"
        BANK_TRANSFER = "BANK_TRANSFER", "Bank Transfer"

    fine = models.ForeignKey(
        Fine,
        on_delete=models.PROTECT,
        related_name="payments",
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )
    payment_method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices,
        default=PaymentMethod.CASH,
    )
    transaction_reference = models.CharField(
        max_length=100,
        blank=True,
    )
    payment_date = models.DateTimeField(default=timezone.now)
    received_by = models.CharField(max_length=150, blank=True)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-payment_date"]
        indexes = [
            models.Index(fields=["fine", "payment_date"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name="fine_payment_amount_positive",
            ),
        ]

    def __str__(self):
        return f"Payment ₹{self.amount} for Fine #{self.fine_id}"

