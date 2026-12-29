
from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

from .base import FineCalculationStrategy


class StandardFineStrategy(FineCalculationStrategy):

    def calculate(
        self,
        loan,
        configuration,
        holidays=None,
        as_of_date=None,
    ):
        if as_of_date is None:
            as_of_date = timezone.localdate()

        if loan.return_date:
            calculation_date = loan.return_date
        else:
            calculation_date = as_of_date

        overdue_start = (
            loan.due_date
            + timedelta(days=configuration.grace_period_days + 1)
        )

        if calculation_date < overdue_start:
            return {
                "days_overdue": 0,
                "fine_amount": Decimal("0.00"),
            }

        holiday_dates = set(holidays or [])

        chargeable_days = 0
        current_date = overdue_start

        while current_date <= calculation_date:
            if (
                not configuration.exclude_holidays
                or current_date not in holiday_dates
            ):
                chargeable_days += 1

            current_date += timedelta(days=1)

        daily_amount = Decimal(configuration.daily_fine_amount)

        fine_amount = daily_amount * chargeable_days

        fine_cap = Decimal(loan.membership.plan.fine_cap)

        fine_amount = min(fine_amount, fine_cap)

        return {
            "days_overdue": chargeable_days,
            "fine_amount": fine_amount.quantize(Decimal("0.01")),
        }
