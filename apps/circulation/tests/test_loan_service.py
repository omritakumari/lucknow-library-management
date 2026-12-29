
from datetime import timedelta

from django.test import TestCase
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.branches.models import Branch
from apps.books.models import Author, Category, Book, BookCopy
from apps.members.models import Member, MembershipPlan, Membership
from apps.circulation.models import Loan, Reservation, Fine, FineConfiguration
from apps.circulation.services.loan_service import LoanService


class LoanServiceTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.branch = Branch.objects.create(
            branch_code="TEST-LKO",
            name="Test Branch",
            city="Lucknow",
        )

        cls.fine_configuration = FineConfiguration.objects.create(
            daily_fine_amount=5,
            grace_period_days=0,
            exclude_holidays=True,
            is_active=True,
        )

        cls.category = Category.objects.create(name="Test Category")

        cls.author = Author.objects.create(
            name="Test Author"
        )

        cls.book = Book.objects.create(
            title="Test Django Book",
            author_ref=cls.author,
            category=cls.category,
        )

        cls.book_copy = BookCopy.objects.create(
            book=cls.book,
            branch=cls.branch,
            accession_number="TEST-001",
            barcode="TEST-BARCODE-001",
            status=BookCopy.Status.AVAILABLE,
        )

        cls.plan = MembershipPlan.objects.create(
            name="Test Plan",
            membership_fee=100,
            duration_days=365,
            max_books_allowed=3,
            loan_period_days=14,
            fine_cap=300,
            renewal_allowed=True,
        )

        cls.member = Member.objects.create(
            member_code="TEST-M001",
            full_name="Test Member",
            phone="9999999999",
            registration_branch=cls.branch,
            status=Member.Status.ACTIVE,
        )

        today = timezone.localdate()

        cls.membership = Membership.objects.create(
            membership_number="TEST-MS001",
            member=cls.member,
            plan=cls.plan,
            branch=cls.branch,
            start_date=today,
            end_date=today + timedelta(days=365),
            status=Membership.Status.ACTIVE,
            amount_paid=100,
        )

    def test_issue_book(self):
        loan = LoanService.issue_book(
            self.member.id,
            self.book_copy.id,
            self.branch.id,
        )

        self.book_copy.refresh_from_db()

        self.assertEqual(loan.status, Loan.Status.ISSUED)
        self.assertEqual(self.book_copy.status, BookCopy.Status.ISSUED)

    def test_return_book(self):
        loan = LoanService.issue_book(
            self.member.id,
            self.book_copy.id,
            self.branch.id,
        )

        returned_loan = LoanService.return_book(loan.id)
        self.book_copy.refresh_from_db()

        self.assertEqual(returned_loan.status, Loan.Status.RETURNED)
        self.assertEqual(self.book_copy.status, BookCopy.Status.AVAILABLE)

    def test_renew_loan(self):
        loan = LoanService.issue_book(
            self.member.id,
            self.book_copy.id,
            self.branch.id,
        )

        original_due_date = loan.due_date
        renewed_loan = LoanService.renew_loan(loan.id)

        self.assertEqual(
            renewed_loan.due_date,
            original_due_date + timedelta(days=14),
        )
        self.assertEqual(renewed_loan.renewal_count, 1)

    def test_unavailable_book_cannot_be_issued(self):
        LoanService.issue_book(
            self.member.id,
            self.book_copy.id,
            self.branch.id,
        )

        with self.assertRaises(ValidationError):
            LoanService.issue_book(
                self.member.id,
                self.book_copy.id,
                self.branch.id,
            )

    def test_return_book_dispatches_waiting_reservation(self):
        loan = LoanService.issue_book(
            self.member.id,
            self.book_copy.id,
            self.branch.id,
        )

        second_member = Member.objects.create(
            member_code="TEST-M002",
            full_name="Second Test Member",
            phone="9999999998",
            registration_branch=self.branch,
            status=Member.Status.ACTIVE,
        )

        today = timezone.localdate()

        Membership.objects.create(
            membership_number="TEST-MS002",
            member=second_member,
            plan=self.plan,
            branch=self.branch,
            start_date=today,
            end_date=today + timedelta(days=365),
            status=Membership.Status.ACTIVE,
            amount_paid=100,
        )

        reservation = Reservation.objects.create(
            member=second_member,
            book=self.book,
            branch=self.branch,
            status=Reservation.Status.WAITING,
        )

        LoanService.return_book(loan.id)

        reservation.refresh_from_db()
        self.book_copy.refresh_from_db()

        self.assertEqual(
            reservation.status,
            Reservation.Status.READY,
        )
        self.assertEqual(
            reservation.reserved_copy_id,
            self.book_copy.id,
        )
        self.assertEqual(
            self.book_copy.status,
            BookCopy.Status.RESERVED,
        )

    def test_return_book_creates_fine_record(self):
        loan = LoanService.issue_book(
            self.member.id,
            self.book_copy.id,
            self.branch.id,
        )

        loan.due_date = timezone.localdate() - timedelta(days=3)
        loan.save(update_fields=["due_date"])

        returned_loan = LoanService.return_book(loan.id)

        fine = Fine.objects.get(loan=returned_loan)

        self.assertEqual(returned_loan.status, Loan.Status.RETURNED)
        self.assertEqual(fine.days_overdue, 3)
        self.assertEqual(fine.total_amount, 15)
