from apps.circulation.services.fine_service import FineService
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.books.models import BookCopy
from apps.members.models import Member, Membership
from apps.circulation.models import Loan
from apps.circulation.services.reservation_service import ReservationService


class LoanService:

    @staticmethod
    @transaction.atomic
    def issue_book(member_id, book_copy_id, branch_id):
        today = timezone.localdate()

        member = Member.objects.select_for_update().get(
            pk=member_id
        )

        book_copy = BookCopy.objects.select_for_update().get(
            pk=book_copy_id
        )

        if member.status != Member.Status.ACTIVE:
            raise ValidationError("This member is not active.")

        membership = (
            Membership.objects.select_for_update()
            .filter(
                member=member,
                status=Membership.Status.ACTIVE,
                start_date__lte=today,
                end_date__gte=today,
            )
            .select_related("plan")
            .order_by("-end_date")
            .first()
        )

        if membership is None:
            raise ValidationError(
                "Member does not have a valid active membership."
            )

        if book_copy.status != BookCopy.Status.AVAILABLE:
            raise ValidationError("This book copy is not available.")

        if not book_copy.book.is_active:
            raise ValidationError("This book is inactive.")

        if not book_copy.branch.is_active:
            raise ValidationError("This branch is inactive.")

        if book_copy.branch_id != branch_id:
            raise ValidationError(
                "Book copy does not belong to the selected branch."
            )

        active_loans = Loan.objects.filter(
            member=member,
            status__in=[
                Loan.Status.ISSUED,
                Loan.Status.OVERDUE,
            ],
        ).count()

        if active_loans >= membership.plan.max_books_allowed:
            raise ValidationError(
                "Member has reached the maximum book issue limit."
            )

        due_date = today + timedelta(
            days=membership.plan.loan_period_days
        )

        loan_number = f"LN-{timezone.now():%Y%m%d%H%M%S%f}"

        loan = Loan.objects.create(
            loan_number=loan_number,
            member=member,
            membership=membership,
            book_copy=book_copy,
            branch_id=branch_id,
            issue_date=today,
            due_date=due_date,
            status=Loan.Status.ISSUED,
        )

        book_copy.status = BookCopy.Status.ISSUED
        book_copy.save(
            update_fields=["status", "updated_at"]
        )

        return loan

    @staticmethod
    @transaction.atomic
    def return_book(loan_id):
        loan = Loan.objects.select_for_update().get(
            pk=loan_id
        )

        if loan.status not in [
            Loan.Status.ISSUED,
            Loan.Status.OVERDUE,
        ]:
            raise ValidationError(
                "This loan cannot be returned."
            )

        book_copy = BookCopy.objects.select_for_update().get(
            pk=loan.book_copy_id
        )

        if book_copy.status != BookCopy.Status.ISSUED:
            raise ValidationError(
                "Book copy status is inconsistent with this loan."
            )

        loan.return_date = timezone.localdate()
        loan.status = Loan.Status.RETURNED

        loan.save(
            update_fields=[
                "return_date",
                "status",
                "updated_at",
            ]
        )

        book_copy.status = BookCopy.Status.AVAILABLE
        book_copy.save(
            update_fields=["status", "updated_at"]
        )

        ReservationService.dispatch_next_reservation(
            book_copy.book_id,
            loan.branch_id,
            book_copy.id,
        )
        FineService.calculate_fine(loan.id, as_of_date=loan.return_date)

        return loan

    @staticmethod
    @transaction.atomic
    def renew_loan(loan_id):
        loan = Loan.objects.select_for_update().get(
            pk=loan_id
        )

        today = timezone.localdate()

        if loan.status != Loan.Status.ISSUED:
            raise ValidationError(
                "Only currently issued loans can be renewed."
            )

        if loan.due_date < today:
            raise ValidationError(
                "Overdue books cannot be renewed."
            )

        membership = loan.membership

        if membership.status != Membership.Status.ACTIVE:
            raise ValidationError(
                "Membership is not active."
            )

        if membership.end_date < today:
            raise ValidationError(
                "Membership has expired."
            )

        if not membership.plan.renewal_allowed:
            raise ValidationError(
                "Renewal is not allowed for this membership plan."
            )

        if loan.renewal_count >= 2:
            raise ValidationError(
                "Maximum renewal limit reached."
            )

        loan.due_date += timedelta(
            days=membership.plan.loan_period_days
        )

        loan.renewal_count += 1

        loan.save(
            update_fields=[
                "due_date",
                "renewal_count",
                "updated_at",
            ]
        )

        return loan
        ReservationService.dispatch_next_reservation(
            book_copy.book_id,
            loan.branch_id,
            book_copy.id,
        )

        FineService.calculate_fine(
            loan.id,
            as_of_date=loan.return_date,
        )

        return loan
