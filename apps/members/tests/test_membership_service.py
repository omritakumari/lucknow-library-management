    

from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.branches.models import Branch
from apps.members.models import (
    Member,
    Membership,
    MembershipPlan,
    MembershipRenewal,
)
from apps.members.services.membership_service import MembershipService


class MembershipServiceTests(TestCase):

    def setUp(self):
        self.branch = Branch.objects.create(
            branch_code="TEST-LKO",
            name="Test Library Branch",
            city="Lucknow",
        )

        self.plan = MembershipPlan.objects.create(
            name="Test Student Plan",
            membership_fee=Decimal("300.00"),
            duration_days=365,
            max_books_allowed=3,
            loan_period_days=14,
            fine_cap=Decimal("300.00"),
            renewal_allowed=True,
        )

        self.member = Member.objects.create(
            member_code="TEST-M001",
            full_name="Test Member",
            phone="9876543210",
            registration_branch=self.branch,
            status=Member.Status.ACTIVE,
        )

    def test_create_membership(self):
        membership = MembershipService.create_membership(
            member_id=self.member.id,
            plan_id=self.plan.id,
            branch_id=self.branch.id,
        )

        self.assertTrue(
            membership.membership_number.startswith("LKO-MEM-")
        )
        self.assertEqual(membership.member, self.member)
        self.assertEqual(membership.plan, self.plan)
        self.assertEqual(membership.amount_paid, Decimal("300.00"))
        self.assertEqual(membership.status, Membership.Status.ACTIVE)

    def test_membership_end_date(self):
        start_date = timezone.localdate()

        membership = MembershipService.create_membership(
            member_id=self.member.id,
            plan_id=self.plan.id,
            branch_id=self.branch.id,
            start_date=start_date,
        )

        self.assertEqual(
            membership.end_date,
            start_date + timedelta(days=364),
        )

    def test_inactive_member_cannot_create_membership(self):
        self.member.status = Member.Status.INACTIVE
        self.member.save()

        with self.assertRaises(ValidationError):
            MembershipService.create_membership(
                member_id=self.member.id,
                plan_id=self.plan.id,
                branch_id=self.branch.id,
            )

    def test_duplicate_active_membership_rejected(self):
        MembershipService.create_membership(
            member_id=self.member.id,
            plan_id=self.plan.id,
            branch_id=self.branch.id,
        )

        with self.assertRaises(ValidationError):
            MembershipService.create_membership(
                member_id=self.member.id,
                plan_id=self.plan.id,
                branch_id=self.branch.id,
            )

    def test_membership_validity(self):
        membership = MembershipService.create_membership(
            member_id=self.member.id,
            plan_id=self.plan.id,
            branch_id=self.branch.id,
        )

        self.assertTrue(
            MembershipService.is_membership_valid(membership)
        )

    def test_expired_membership_is_invalid(self):
        membership = MembershipService.create_membership(
            member_id=self.member.id,
            plan_id=self.plan.id,
            branch_id=self.branch.id,
        )

        past_date = timezone.localdate() - timedelta(days=1)

        membership.start_date = past_date - timedelta(days=365)
        membership.end_date = past_date
        membership.save()

        self.assertFalse(
            MembershipService.is_membership_valid(
                membership,
                check_date=timezone.localdate(),
            )
        )

    def test_renew_membership(self):
        membership = MembershipService.create_membership(
            member_id=self.member.id,
            plan_id=self.plan.id,
            branch_id=self.branch.id,
        )

        old_end_date = membership.end_date

        renewed = MembershipService.renew_membership(membership.id)

        self.assertEqual(
            renewed.start_date,
            old_end_date + timedelta(days=1),
        )
        self.assertEqual(
            renewed.end_date,
            renewed.start_date + timedelta(days=364),
        )
        self.assertEqual(renewed.status, Membership.Status.ACTIVE)

    def test_cancelled_membership_cannot_be_renewed(self):
        membership = MembershipService.create_membership(
            member_id=self.member.id,
            plan_id=self.plan.id,
            branch_id=self.branch.id,
        )

        membership.status = Membership.Status.CANCELLED
        membership.save()

        with self.assertRaises(ValidationError):
            MembershipService.renew_membership(membership.id)

    def test_renewal_history_is_saved(self):
        membership = MembershipService.create_membership(
            member_id=self.member.id,
            plan_id=self.plan.id,
            branch_id=self.branch.id,
        )

        old_end_date = membership.end_date

        renewed = MembershipService.renew_membership(
            membership.id,
            amount_paid=Decimal("350.00"),
            remarks="Annual renewal",
        )

        history = MembershipRenewal.objects.get(
            membership=membership
        )

        self.assertEqual(history.previous_end_date, old_end_date)
        self.assertEqual(
            history.new_start_date,
            old_end_date + timedelta(days=1),
        )
        self.assertEqual(history.new_end_date, renewed.end_date)
        self.assertEqual(history.amount_paid, Decimal("350.00"))
        self.assertEqual(history.remarks, "Annual renewal")

    def test_multiple_renewals_create_separate_history(self):
        membership = MembershipService.create_membership(
            member_id=self.member.id,
            plan_id=self.plan.id,
            branch_id=self.branch.id,
        )

        MembershipService.renew_membership(membership.id)
        MembershipService.renew_membership(membership.id)

        self.assertEqual(
            MembershipRenewal.objects.filter(
                membership=membership
            ).count(),
            2,
        )

    def test_negative_renewal_amount_rejected(self):
        membership = MembershipService.create_membership(
            member_id=self.member.id,
            plan_id=self.plan.id,
            branch_id=self.branch.id,
        )

        with self.assertRaises(ValidationError):
            MembershipService.renew_membership(
                membership.id,
                amount_paid=Decimal("-100.00"),
            )

        self.assertEqual(
            MembershipRenewal.objects.filter(
                membership=membership
            ).count(),
            0,
        )
