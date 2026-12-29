
from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone

from apps.books.models import Book, BookCopy, Category
from apps.branches.models import Branch
from apps.members.models import Member, Membership
from apps.circulation.models import Loan, Reservation, Fine, FinePayment


class DashboardService:

    @staticmethod
    def get_dashboard_statistics():
        today = timezone.localdate()

        return {
            "total_branches": Branch.objects.filter(
                is_active=True
            ).count(),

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

            "total_categories": Category.objects.count(),

            "total_members": Member.objects.count(),

            "active_members": Member.objects.filter(
                status="ACTIVE"
            ).count(),

            "active_memberships": Membership.objects.filter(
                status="ACTIVE",
                end_date__gte=today,
                member__status="ACTIVE"
            ).count(),

            "total_loans": Loan.objects.count(),

            "active_loans": Loan.objects.filter(
                status__in=["ISSUED", "OVERDUE"]
            ).count(),

            "overdue_loans": Loan.objects.filter(
                due_date__lt=today,
                return_date__isnull=True,
                status__in=["ISSUED", "OVERDUE"]
            ).count(),

            "waiting_reservations": Reservation.objects.filter(
                status="WAITING"
            ).count(),

            "ready_reservations": Reservation.objects.filter(
                status="READY"
            ).count(),

            "unpaid_fines": Fine.objects.filter(
                status__in=["UNPAID", "PARTIAL"]
            ).count(),
        }

    @staticmethod
    def get_branch_statistics():
        return Branch.objects.filter(
            is_active=True
        ).annotate(
            total_books=Count("book_copies__book", distinct=True),
            total_copies=Count("book_copies", distinct=True),
        ).order_by("name")

    @staticmethod
    def get_recent_activity(limit=10):
        activities = []

        recent_loans = Loan.objects.select_related(
            "member",
            "book_copy__book",
        ).order_by("-created_at")[:limit]

        for loan in recent_loans:
            activities.append({
                "type": "Loan",
                "description": (
                    f"{loan.member.full_name} - "
                    f"{loan.book_copy.book.title}"
                ),
                "status": loan.get_status_display(),
                "timestamp": loan.created_at,
            })

        recent_reservations = Reservation.objects.select_related(
            "member",
            "book",
        ).order_by("-created_at")[:limit]

        for reservation in recent_reservations:
            activities.append({
                "type": "Reservation",
                "description": (
                    f"{reservation.member.full_name} reserved "
                    f"{reservation.book.title}"
                ),
                "status": reservation.get_status_display(),
                "timestamp": reservation.created_at,
            })

        recent_payments = FinePayment.objects.select_related(
            "fine__member",
        ).order_by("-payment_date")[:limit]

        for payment in recent_payments:
            activities.append({
                "type": "Fine Payment",
                "description": (
                    f"{payment.fine.member.full_name} paid "
                    f"Rs. {payment.amount}"
                ),
                "status": payment.get_payment_method_display(),
                "timestamp": payment.payment_date,
            })

        activities.sort(
            key=lambda activity: activity["timestamp"],
            reverse=True,
        )

        return activities[:limit]

    @staticmethod
    def get_monthly_book_issues():
        return list(
            Loan.objects.annotate(
                month=TruncMonth("issue_date")
            ).values("month").annotate(
                total_issues=Count("id")
            ).order_by("month")
        )

    @staticmethod
    def get_monthly_fine_collection():
        return list(
            FinePayment.objects.annotate(
                month=TruncMonth("payment_date")
            ).values("month").annotate(
                total_collection=Sum("amount")
            ).order_by("month")
        )

    @staticmethod
    def get_branch_circulation_statistics():
        return list(
            Branch.objects.filter(
                is_active=True
            ).annotate(
                total_issues=Count("loans")
            ).order_by("name").values(
                "name",
                "total_issues",
            )
        )
