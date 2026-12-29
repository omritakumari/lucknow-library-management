
from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.branches.models import Branch
from apps.books.models import Author, Book, BookCopy, Category
from apps.members.models import Member, Membership, MembershipPlan
from apps.circulation.models import Loan, Fine
from apps.circulation.services.payment_service import (
    FinePaymentService,
)


class FinePaymentServiceTests(TestCase):

    def setUp(self):
        self.branch = Branch.objects.create(
            branch_code="PAY-BR",
            name="Payment Test Branch",
            city="Lucknow",
        )
        self.category = Category.objects.create(
            name="Payment Test Category"
        )

        self.author = Author.objects.create(
            name="Test Author"
        )

        self.book = Book.objects.create(
            title="Payment Testing Book",
            author_ref=self.author,
            category=self.category,
        )
       

        self.copy = BookCopy.objects.create(
            book=self.book,
            branch=self.branch,
            accession_number="PAY-001",
            barcode="PAY-BAR-001",
        )

        self.plan = MembershipPlan.objects.create(
            name="Payment Test Plan",
            membership_fee=100,
            duration_days=365,
            max_books_allowed=3,
            loan_period_days=14,
            fine_cap=500,
        )

        self.member = Member.objects.create(
            member_code="PAY-M001",
            full_name="Payment Test Member",
            phone="9876543210",
            registration_branch=self.branch,
        )

        today = timezone.localdate()

        self.membership = Membership.objects.create(
            membership_number="PAY-MEM001",
            member=self.member,
            plan=self.plan,
            branch=self.branch,
            start_date=today,
            end_date=today + timedelta(days=365),
            status=Membership.Status.ACTIVE,
        )

        self.loan = Loan.objects.create(
            loan_number="PAY-LN001",
            member=self.member,
            membership=self.membership,
            book_copy=self.copy,
            branch=self.branch,
            issue_date=today - timedelta(days=10),
            due_date=today - timedelta(days=5),
            status=Loan.Status.RETURNED,
            return_date=today,
        )

        self.fine = Fine.objects.create(
            loan=self.loan,
            member=self.member,
            days_overdue=5,
            total_amount=Decimal("100.00"),
            paid_amount=Decimal("0.00"),
            status=Fine.Status.UNPAID,
        )

    def test_record_partial_payment(self):
        payment = FinePaymentService.record_payment(
            fine_id=self.fine.id,
            amount="40.00",
            payment_method="CASH",
        )

        self.fine.refresh_from_db()

        self.assertEqual(
            payment.amount,
            Decimal("40.00"),
        )
        self.assertEqual(
            self.fine.paid_amount,
            Decimal("40.00"),
        )
        self.assertEqual(
            self.fine.status,
            Fine.Status.PARTIAL,
        )

    def test_record_full_payment(self):
        payment = FinePaymentService.record_payment(
            fine_id=self.fine.id,
            amount="100.00",
            payment_method="UPI",
            transaction_reference="UPI-TEST-001",
        )

        self.fine.refresh_from_db()

        self.assertEqual(
            payment.amount,
            Decimal("100.00"),
        )
        self.assertEqual(
            self.fine.paid_amount,
            Decimal("100.00"),
        )
        self.assertEqual(
            self.fine.status,
            Fine.Status.PAID,
        )

    def test_multiple_partial_payments(self):
        FinePaymentService.record_payment(
            self.fine.id,
            "30.00",
            "CASH",
        )

        FinePaymentService.record_payment(
            self.fine.id,
            "70.00",
            "CARD",
        )

        self.fine.refresh_from_db()

        self.assertEqual(
            self.fine.paid_amount,
            Decimal("100.00"),
        )
        self.assertEqual(
            self.fine.status,
            Fine.Status.PAID,
        )
        self.assertEqual(
            self.fine.payments.count(),
            2,
        )

    def test_zero_payment_rejected(self):
        with self.assertRaises(ValidationError):
            FinePaymentService.record_payment(
                self.fine.id,
                "0.00",
                "CASH",
            )

    def test_overpayment_rejected(self):
        with self.assertRaises(ValidationError):
            FinePaymentService.record_payment(
                self.fine.id,
                "150.00",
                "CASH",
            )

        self.fine.refresh_from_db()

        self.assertEqual(
            self.fine.paid_amount,
            Decimal("0.00"),
        )

    def test_invalid_payment_method_rejected(self):
        with self.assertRaises(ValidationError):
            FinePaymentService.record_payment(
                self.fine.id,
                "50.00",
                "BITCOIN",
            )

    def test_payment_on_paid_fine_rejected(self):
        self.fine.paid_amount = Decimal("100.00")
        self.fine.status = Fine.Status.PAID
        self.fine.save()

        with self.assertRaises(ValidationError):
            FinePaymentService.record_payment(
                self.fine.id,
                "10.00",
                "CASH",
            )

    def test_payment_on_waived_fine_rejected(self):
        self.fine.status = Fine.Status.WAIVED
        self.fine.save()

        with self.assertRaises(ValidationError):
            FinePaymentService.record_payment(
                self.fine.id,
                "10.00",
                "CASH",
            )
