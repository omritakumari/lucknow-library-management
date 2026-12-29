
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.members.models import (
    Member,
    Membership,
    MembershipPlan,
    MembershipRenewal,
)


class MembershipService:

    @staticmethod
    def generate_membership_number():
        last_membership = (
            Membership.objects
            .select_for_update()
            .order_by("-id")
            .first()
        )

        next_number = (
            last_membership.id + 1
            if last_membership
            else 1
        )

        return f"LKO-MEM-{next_number:06d}"

    @staticmethod
    @transaction.atomic
    def create_membership(
        member_id,
        plan_id,
        branch_id,
        amount_paid=None,
        start_date=None,
    ):
        member = Member.objects.select_for_update().get(pk=member_id)

        if member.status != Member.Status.ACTIVE:
            raise ValidationError(
                "Membership cannot be created for an inactive member."
            )

        plan = MembershipPlan.objects.get(
            pk=plan_id,
            is_active=True,
        )

        if start_date is None:
            start_date = timezone.localdate()

        existing_membership = Membership.objects.filter(
            member=member,
            status=Membership.Status.ACTIVE,
            end_date__gte=start_date,
        ).exists()

        if existing_membership:
            raise ValidationError(
                "Member already has an active membership."
            )

        if amount_paid is None:
            amount_paid = plan.membership_fee

        membership = Membership.objects.create(
            membership_number=MembershipService.generate_membership_number(),
            member=member,
            plan=plan,
            branch_id=branch_id,
            start_date=start_date,
            end_date=start_date + timedelta(
                days=plan.duration_days - 1
            ),
            amount_paid=amount_paid,
            status=Membership.Status.ACTIVE,
        )

        return membership

    @staticmethod
    def is_membership_valid(membership, check_date=None):
        if check_date is None:
            check_date = timezone.localdate()

        return (
            membership.status == Membership.Status.ACTIVE
            and membership.start_date <= check_date <= membership.end_date
            and membership.member.status == Member.Status.ACTIVE
        )

    @staticmethod
    @transaction.atomic
    def renew_membership(
        membership_id,
        amount_paid=None,
        remarks="",
    ):
        membership = (
            Membership.objects
            .select_for_update()
            .select_related("member", "plan")
            .get(pk=membership_id)
        )

        if membership.status == Membership.Status.CANCELLED:
            raise ValidationError(
                "Cancelled membership cannot be renewed."
            )

        if not membership.plan.is_active:
            raise ValidationError(
                "Inactive membership plan cannot be renewed."
            )

        if not membership.plan.renewal_allowed:
            raise ValidationError(
                "Renewal is not allowed for this plan."
            )

        if membership.member.status != Member.Status.ACTIVE:
            raise ValidationError(
                "Inactive member cannot renew membership."
            )

        if amount_paid is None:
            amount_paid = membership.plan.membership_fee

        try:
            amount_paid = round(float(amount_paid), 2)
        except (TypeError, ValueError):
            raise ValidationError("Invalid renewal payment amount.")

        if amount_paid < 0:
            raise ValidationError(
                "Renewal payment cannot be negative."
            )

        today = timezone.localdate()

        previous_end_date = membership.end_date

        if (
            membership.status == Membership.Status.ACTIVE
            and membership.end_date >= today
        ):
            new_start_date = membership.end_date + timedelta(days=1)
        else:
            new_start_date = today

        new_end_date = (
            new_start_date
            + timedelta(days=membership.plan.duration_days - 1)
        )

        MembershipRenewal.objects.create(
            membership=membership,
            previous_end_date=previous_end_date,
            new_start_date=new_start_date,
            new_end_date=new_end_date,
            amount_paid=amount_paid,
            remarks=remarks,
        )

        membership.start_date = new_start_date
        membership.end_date = new_end_date
        membership.status = Membership.Status.ACTIVE
        membership.amount_paid = amount_paid

        membership.save(
            update_fields=[
                "start_date",
                "end_date",
                "status",
                "amount_paid",
                "updated_at",
            ]
        )

        return membership
