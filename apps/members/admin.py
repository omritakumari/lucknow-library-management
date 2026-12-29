

from django.contrib import admin

from .models import (
    Member,
    Membership,
    MembershipPlan,
    MembershipRenewal,
)


@admin.register(MembershipPlan)
class MembershipPlanAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "membership_fee",
        "duration_days",
        "max_books_allowed",
        "loan_period_days",
        "renewal_allowed",
        "is_active",
    )

    list_filter = ("is_active", "renewal_allowed")

    search_fields = ("name",)


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):

    list_display = (
        "member_code",
        "full_name",
        "phone",
        "registration_branch",
        "status",
        "joined_at",
    )

    list_filter = (
        "status",
        "gender",
        "registration_branch",
    )

    search_fields = (
        "member_code",
        "full_name",
        "email",
        "phone",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):

    list_display = (
        "membership_number",
        "member",
        "plan",
        "branch",
        "start_date",
        "end_date",
        "status",
        "amount_paid",
    )

    list_filter = (
        "status",
        "plan",
        "branch",
    )

    search_fields = (
        "membership_number",
        "member__member_code",
        "member__full_name",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(MembershipRenewal)
class MembershipRenewalAdmin(admin.ModelAdmin):

    list_display = (
        "membership",
        "previous_end_date",
        "new_start_date",
        "new_end_date",
        "amount_paid",
        "renewed_at",
    )

    list_filter = (
        "renewed_at",
    )

    search_fields = (
        "membership__membership_number",
        "membership__member__full_name",
    )

    readonly_fields = (
        "renewed_at",
    )
