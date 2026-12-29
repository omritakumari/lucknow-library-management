

from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.branches.models import Branch
from apps.books.models import Author, Book, BookCopy, Category
from apps.members.models import Member, Membership, MembershipPlan
from apps.circulation.models import (
    Loan,
    Fine,
    FineConfiguration,
    LibraryHoliday,
)
from apps.circulation.services.fine_service import FineService


class FineServiceTests(TestCase):

    def setUp(self):
        self.branch = Branch.objects.create(
            branch_code="FINE-BR",
            name="Fine Test Branch",
            city="Lucknow",
        )

        self.category = Category.objects.create(
            name="Fine Test Category"
        )

        self.author = Author.objects.create(
            name="Test Author"
        )

        self.book = Book.objects.create(
            title="Fine Testing Book",
            author_ref=self.author,
            category=self.category,
        )

        self.copy = BookCopy.objects.create(
            book=self.book,
            branch=self.branch,
            accession_number="FINE-001",
            barcode="FINE-BAR-001",
        )

        self.plan = MembershipPlan.objects.create(
            name="Fine Test Plan",
            membership_fee=100,
            duration_days=365,
            max_books_allowed=3,
            loan_period_days=14,
            fine_cap=100,
        )

        self.member = Member.objects.create(
            member_code="FINE-M001",
            full_name="Fine Test Member",
            phone="9876543210",
            registration_branch=self.branch,
        )

        today = timezone.localdate()

        self.membership = Membership.objects.create(
            membership_number="FINE-MEM001",
            member=self.member,
            plan=self.plan,
            branch=self.branch,
            start_date=today - timedelta(days=30),
            end_date=today + timedelta(days=335),
            status=Membership.Status.ACTIVE,
        )

        self.configuration = FineConfiguration.objects.create(
            daily_fine_amount=Decimal("5.00"),
            grace_period_days=0,
            exclude_holidays=True,
            is_active=True,
        )

        self.loan = Loan.objects.create(
            loan_number="FINE-LN001",
            member=self.member,
            membership=self.membership,
            book_copy=self.copy,
            branch=self.branch,
            issue_date=today - timedelta(days=20),
            due_date=today - timedelta(days=5),
            status=Loan.Status.ISSUED,
        )

    def test_calculate_fine(self):
        fine = FineService.calculate_fine(self.loan.id)

        self.assertEqual(fine.days_overdue, 5)
        self.assertEqual(fine.total_amount, Decimal("25.00"))
        self.assertEqual(fine.status, Fine.Status.UNPAID)

    def test_grace_period_excluded(self):
        self.configuration.grace_period_days = 2
        self.configuration.save()

        fine = FineService.calculate_fine(self.loan.id)

        self.assertEqual(fine.days_overdue, 3)
        self.assertEqual(fine.total_amount, Decimal("15.00"))

    def test_holiday_excluded_from_fine(self):
        today = timezone.localdate()

        LibraryHoliday.objects.create(
            name="Test Holiday",
            holiday_date=today - timedelta(days=2),
            is_active=True,
        )

        fine = FineService.calculate_fine(self.loan.id)

        self.assertEqual(fine.days_overdue, 4)
        self.assertEqual(fine.total_amount, Decimal("20.00"))

    def test_fine_cap_applied(self):
        self.plan.fine_cap = Decimal("10.00")
        self.plan.save()

        fine = FineService.calculate_fine(self.loan.id)

        self.assertEqual(fine.total_amount, Decimal("10.00"))

    def test_no_fine_within_grace_period(self):
        today = timezone.localdate()

        self.loan.due_date = today - timedelta(days=1)
        self.loan.save()

        self.configuration.grace_period_days = 2
        self.configuration.save()

        fine = FineService.calculate_fine(self.loan.id)

        self.assertEqual(fine.days_overdue, 0)
        self.assertEqual(fine.total_amount, Decimal("0.00"))

    def test_fine_recalculation_updates_existing_record(self):
        fine = FineService.calculate_fine(self.loan.id)
        original_id = fine.id

        self.configuration.daily_fine_amount = Decimal("10.00")
        self.configuration.save()

        updated_fine = FineService.calculate_fine(self.loan.id)

        self.assertEqual(updated_fine.id, original_id)
        self.assertEqual(
            updated_fine.total_amount,
            Decimal("50.00"),
        )

    def test_missing_configuration_raises_error(self):
        self.configuration.is_active = False
        self.configuration.save()

        with self.assertRaises(ValidationError):
            FineService.calculate_fine(self.loan.id)
