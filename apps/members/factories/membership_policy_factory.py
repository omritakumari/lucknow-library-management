
from decimal import Decimal

from django.core.exceptions import ValidationError

from apps.members.models import MembershipPlan


class MembershipPolicyFactory:
    """
    Factory for creating standard library membership plans.
    """

    PLAN_CONFIGURATIONS = {
        "STUDENT": {
            "name": "Student",
            "membership_fee": Decimal("300.00"),
            "duration_days": 365,
            "max_books_allowed": 3,
            "loan_period_days": 14,
            "fine_cap": Decimal("300.00"),
            "renewal_allowed": True,
        },
        "REGULAR": {
            "name": "Regular",
            "membership_fee": Decimal("600.00"),
            "duration_days": 365,
            "max_books_allowed": 5,
            "loan_period_days": 21,
            "fine_cap": Decimal("500.00"),
            "renewal_allowed": True,
        },
        "PREMIUM": {
            "name": "Premium",
            "membership_fee": Decimal("1000.00"),
            "duration_days": 365,
            "max_books_allowed": 10,
            "loan_period_days": 30,
            "fine_cap": Decimal("1000.00"),
            "renewal_allowed": True,
        },
    }

    @classmethod
    def create_plan(cls, plan_type, **overrides):
        plan_key = str(plan_type).strip().upper()

        if plan_key not in cls.PLAN_CONFIGURATIONS:
            raise ValidationError(
                f"Unsupported membership plan: {plan_type}"
            )

        configuration = cls.PLAN_CONFIGURATIONS[plan_key].copy()
        configuration.update(overrides)

        plan_name = configuration["name"]

        plan, created = MembershipPlan.objects.get_or_create(
            name=plan_name,
            defaults=configuration,
        )

        if not created and overrides:
            raise ValidationError(
                f"Plan '{plan_name}' already exists. "
                "Existing plans cannot be overwritten by the factory."
            )

        return plan
