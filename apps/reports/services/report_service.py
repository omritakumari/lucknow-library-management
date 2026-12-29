
from decimal import Decimal

from django.db.models import Count, Sum, F, Q
from django.utils import timezone

from apps.books.models import Book, BookCopy
from apps.branches.models import Branch
from apps.members.models import Member
from apps.circulation.models import Loan, Fine, FinePayment


class ReportService:

    @staticmethod
    def get_overview_report():
        today = timezone.localdate()

        return {
            "total_books": Book.objects.filter(
                is_active=True
            ).count(),

            "total_copies": BookCopy.objects.count(),

            "available_copies": BookCopy.objects.filter(
                status=BookCopy.Status.AVAILABLE
            ).count(),

            "issued_copies": BookCopy.objects.filter(
                status=BookCopy.Status.ISSUED
            ).count(),

            "total_members": Member.objects.count(),

            "active_members": Member.objects.filter(
                status=Member.Status.ACTIVE
            ).count(),

            "total_loans": Loan.objects.count(),

            "active_loans": Loan.objects.filter(
                status=Loan.Status.ISSUED
            ).count(),

            "overdue_loans": Loan.objects.filter(
                due_date__lt=today,
                return_date__isnull=True,
                status__in=[
                    Loan.Status.ISSUED,
                    Loan.Status.OVERDUE,
                ],
            ).count(),

            "total_fines": Fine.objects.count(),
        }

    @staticmethod
    def get_inventory_report():
        return list(
            Branch.objects.filter(
                is_active=True
            ).annotate(
                total_copies=Count(
                    "book_copies",
                    distinct=True,
                ),
                available_copies=Count(
                    "book_copies",
                    filter=Q(
                        book_copies__status=BookCopy.Status.AVAILABLE
                    ),
                    distinct=True,
                ),
                issued_copies=Count(
                    "book_copies",
                    filter=Q(
                        book_copies__status=BookCopy.Status.ISSUED
                    ),
                    distinct=True,
                ),
            ).values(
                "id",
                "branch_code",
                "name",
                "total_copies",
                "available_copies",
                "issued_copies",
            ).order_by("name")
        )

    @staticmethod
    def get_circulation_report():
        today = timezone.localdate()

        return {
            "total_loans": Loan.objects.count(),

            "issued": Loan.objects.filter(
                status=Loan.Status.ISSUED
            ).count(),

            "returned": Loan.objects.filter(
                status=Loan.Status.RETURNED
            ).count(),

            "overdue": Loan.objects.filter(
                due_date__lt=today,
                return_date__isnull=True,
                status__in=[
                    Loan.Status.ISSUED,
                    Loan.Status.OVERDUE,
                ],
            ).count(),

            "lost": Loan.objects.filter(
                status=Loan.Status.LOST
            ).count(),

            "branch_circulation": list(
                Branch.objects.filter(
                    is_active=True
                ).annotate(
                    total_issues=Count("loans", distinct=True)
                ).values(
                    "name",
                    "total_issues",
                ).order_by("name")
            ),
        }

    @staticmethod
    def get_fine_report():
        fine_totals = Fine.objects.aggregate(
            total_assessed=Sum("total_amount"),
            total_paid=Sum("paid_amount"),
        )

        payment_total = FinePayment.objects.aggregate(
            total_collected=Sum("amount")
        )

        total_assessed = (
            fine_totals["total_assessed"] or Decimal("0.00")
        )

        total_paid = (
            fine_totals["total_paid"] or Decimal("0.00")
        )

        total_collected = (
            payment_total["total_collected"] or Decimal("0.00")
        )

        return {
            "total_fines": Fine.objects.count(),

            "unpaid_fines": Fine.objects.filter(
                status=Fine.Status.UNPAID
            ).count(),

            "partially_paid_fines": Fine.objects.filter(
                status=Fine.Status.PARTIAL
            ).count(),

            "paid_fines": Fine.objects.filter(
                status=Fine.Status.PAID
            ).count(),

            "waived_fines": Fine.objects.filter(
                status=Fine.Status.WAIVED
            ).count(),

            "total_assessed": total_assessed,

            "total_paid": total_paid,

            "total_collected": total_collected,

            "outstanding_amount": max(
                total_assessed - total_paid,
                Decimal("0.00"),
            ),
        }
