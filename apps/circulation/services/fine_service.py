
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.circulation.models import (
    Fine,
    FineConfiguration,
    LibraryHoliday,
    Loan,
)
from domain.fine_strategies.standard import StandardFineStrategy


class FineService:

    @staticmethod
    def get_active_configuration():
        configurations = FineConfiguration.objects.filter(
            is_active=True
        ).order_by("-updated_at", "-id")

        configuration = configurations.first()

        if configuration is None:
            raise ValidationError(
                "No active fine configuration found."
            )

        return configuration

    @staticmethod
    @transaction.atomic
    def calculate_fine(loan_id, as_of_date=None):
        loan = (
            Loan.objects.select_for_update()
            .select_related("membership__plan", "member")
            .get(pk=loan_id)
        )

        if loan.status == Loan.Status.LOST:
            raise ValidationError(
                "Fine calculation for lost books is not supported yet."
            )

        if loan.status not in [
            Loan.Status.ISSUED,
            Loan.Status.OVERDUE,
            Loan.Status.RETURNED,
        ]:
            raise ValidationError(
                "Fine cannot be calculated for this loan."
            )

        configuration = FineService.get_active_configuration()

        if as_of_date is None:
            as_of_date = timezone.localdate()

        holidays = []

        if configuration.exclude_holidays:
            holidays = list(
                LibraryHoliday.objects.filter(
                    is_active=True,
                    holiday_date__lte=as_of_date,
                ).values_list("holiday_date", flat=True)
            )

        strategy = StandardFineStrategy()

        result = strategy.calculate(
            loan=loan,
            configuration=configuration,
            holidays=holidays,
            as_of_date=as_of_date,
        )

        fine, created = Fine.objects.get_or_create(
            loan=loan,
            defaults={
                "member": loan.member,
                "days_overdue": result["days_overdue"],
                "total_amount": result["fine_amount"],
                "status": (
                    Fine.Status.UNPAID
                    if result["fine_amount"] > Decimal("0.00")
                    else Fine.Status.PAID
                ),
            },
        )

        if not created:
            if fine.paid_amount > result["fine_amount"]:
                raise ValidationError(
                    "Recalculated fine cannot be less than amount already paid."
                )

            fine.days_overdue = result["days_overdue"]
            fine.total_amount = result["fine_amount"]

            if fine.total_amount == Decimal("0.00"):
                fine.status = Fine.Status.PAID
            elif fine.paid_amount == Decimal("0.00"):
                fine.status = Fine.Status.UNPAID
            elif fine.paid_amount >= fine.total_amount:
                fine.status = Fine.Status.PAID
            else:
                fine.status = Fine.Status.PARTIAL

            fine.save(
                update_fields=[
                    "days_overdue",
                    "total_amount",
                    "status",
                    "updated_at",
                ]
            )

        return fine
