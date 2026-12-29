
from django.contrib import admin
from .models import Branch


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):

    list_display = (
        "branch_code",
        "name",
        "city",
        "phone",
        "is_active",
    )

    list_filter = (
        "is_active",
        "city",
        "state",
    )

    search_fields = (
        "branch_code",
        "name",
        "city",
        "phone",
        "email",
    )

    list_editable = (
        "is_active",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

