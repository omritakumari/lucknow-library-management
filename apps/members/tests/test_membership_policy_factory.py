
from decimal import Decimal

from django.test import TestCase
from django.core.exceptions import ValidationError

from apps.members.models import MembershipPlan
from apps.members.factories.membership_policy_factory import (
    MembershipPolicyFactory,
)


class MembershipPolicyFactoryTests(TestCase):

    def test_create_student_plan(self):
        plan = MembershipPolicyFactory.create_plan("STUDENT")

        self.assertEqual(plan.name, "Student")
        self.assertEqual(plan.membership_fee, Decimal("300.00"))
        self.assertEqual(plan.max_books_allowed, 3)
        self.assertEqual(plan.loan_period_days, 14)

    def test_create_regular_plan(self):
        plan = MembershipPolicyFactory.create_plan("REGULAR")

        self.assertEqual(plan.name, "Regular")
        self.assertEqual(plan.membership_fee, Decimal("600.00"))
        self.assertEqual(plan.max_books_allowed, 5)
        self.assertEqual(plan.loan_period_days, 21)

    def test_create_premium_plan(self):
        plan = MembershipPolicyFactory.create_plan("PREMIUM")

        self.assertEqual(plan.name, "Premium")
        self.assertEqual(plan.membership_fee, Decimal("1000.00"))
        self.assertEqual(plan.max_books_allowed, 10)
        self.assertEqual(plan.loan_period_days, 30)

    def test_plan_creation_is_case_insensitive(self):
        plan = MembershipPolicyFactory.create_plan("student")

        self.assertEqual(plan.name, "Student")

    def test_duplicate_plan_does_not_create_duplicate(self):
        first = MembershipPolicyFactory.create_plan("STUDENT")
        second = MembershipPolicyFactory.create_plan("STUDENT")

        self.assertEqual(first.pk, second.pk)
        self.assertEqual(
            MembershipPlan.objects.filter(name="Student").count(),
            1,
        )

    def test_unsupported_plan_raises_error(self):
        with self.assertRaises(ValidationError):
            MembershipPolicyFactory.create_plan("GOLD")

    def test_custom_plan_override(self):
        plan = MembershipPolicyFactory.create_plan(
            "STUDENT",
            name="Student Custom",
            membership_fee=Decimal("250.00"),
        )

        self.assertEqual(plan.name, "Student Custom")
        self.assertEqual(plan.membership_fee, Decimal("250.00"))

    def test_existing_plan_cannot_be_overwritten(self):
        MembershipPolicyFactory.create_plan("STUDENT")

        with self.assertRaises(ValidationError):
            MembershipPolicyFactory.create_plan(
                "STUDENT",
                membership_fee=Decimal("200.00"),
            )
