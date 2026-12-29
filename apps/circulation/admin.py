
from django.contrib import admin

from .models import (
    Loan,
    Reservation,
    LibraryHoliday,
    FineConfiguration,
    Fine,
    FinePayment,
)


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = (
        "loan_number",
        "member",
        "book_copy",
        "branch",
        "issue_date",
        "due_date",
        "return_date",
        "status",
    )
    list_filter = ("status", "branch", "issue_date")
    search_fields = (
        "loan_number",
        "member__full_name",
        "member__member_code",
        "book_copy__accession_number",
    )
    readonly_fields = ("created_at", "updated_at")


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "member",
        "book",
        "branch",
        "status",
        "reserved_copy",
        "requested_at",
        "expires_at",
    )
    list_filter = ("status", "branch", "requested_at")
    search_fields = (
        "member__full_name",
        "member__member_code",
        "book__title",
    )
    readonly_fields = (
        "requested_at",
        "ready_at",
        "fulfilled_at",
        "created_at",
        "updated_at",
    )


@admin.register(LibraryHoliday)
class LibraryHolidayAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "holiday_date",
        "is_active",
    )
    list_filter = ("is_active", "holiday_date")
    search_fields = ("name",)
    date_hierarchy = "holiday_date"


@admin.register(FineConfiguration)
class FineConfigurationAdmin(admin.ModelAdmin):
    list_display = (
        "daily_fine_amount",
        "grace_period_days",
        "exclude_holidays",
        "is_active",
        "updated_at",
    )
    list_filter = ("is_active", "exclude_holidays")
    readonly_fields = ("updated_at",)


@admin.register(Fine)
class FineAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "loan",
        "member",
        "days_overdue",
        "total_amount",
        "paid_amount",
        "status",
        "assessed_at",
    )
    list_filter = ("status", "assessed_at")
    search_fields = (
        "loan__loan_number",
        "member__full_name",
        "member__member_code",
    )
    readonly_fields = (
        "assessed_at",
        "created_at",
        "updated_at",
    )


@admin.register(FinePayment)
class FinePaymentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "fine",
        "amount",
        "payment_method",
        "payment_date",
        "received_by",
    )
    list_filter = ("payment_method", "payment_date")
    search_fields = (
        "fine__loan__loan_number",
        "fine__member__full_name",
        "transaction_reference",
    )
    readonly_fields = ("created_at",)
