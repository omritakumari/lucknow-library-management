
from datetime import timedelta

from django.test import TestCase
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.branches.models import Branch
from apps.books.models import Author, Book, BookCopy, Category

from apps.members.models import Member, Membership, MembershipPlan
from apps.circulation.models import Reservation
from apps.circulation.services.reservation_service import ReservationService


class ReservationServiceTests(TestCase):

    def setUp(self):
        self.branch = Branch.objects.create(
            branch_code="TEST-BR",
            name="Test Branch",
            city="Lucknow",
        )
        self.category = Category.objects.create(name="Test Category")

        self.author = Author.objects.create(
            name="Test Author"
        )

        self.book = Book.objects.create(
            title="Test Django Book",
            author_ref=self.author,
            category=self.category,
        )
       
        self.copy = BookCopy.objects.create(
            book=self.book,
            branch=self.branch,
            accession_number="TEST-001",
            barcode="TEST-BAR-001",
            status=BookCopy.Status.AVAILABLE,
        )

        self.plan = MembershipPlan.objects.create(
            name="Test Plan",
            membership_fee=100,
            duration_days=365,
            max_books_allowed=3,
            loan_period_days=14,
            fine_cap=300,
        )

        self.member = Member.objects.create(
            member_code="TEST-M001",
            full_name="Test Member",
            phone="9876543210",
            registration_branch=self.branch,
            status=Member.Status.ACTIVE,
        )

        today = timezone.localdate()

        self.membership = Membership.objects.create(
            membership_number="TEST-MEM001",
            member=self.member,
            plan=self.plan,
            branch=self.branch,
            start_date=today,
            end_date=today + timedelta(days=365),
            status=Membership.Status.ACTIVE,
        )

    def create_second_member(self):
        member = Member.objects.create(
            member_code="TEST-M002",
            full_name="Second Test Member",
            phone="9876543211",
            registration_branch=self.branch,
            status=Member.Status.ACTIVE,
        )

        today = timezone.localdate()

        Membership.objects.create(
            membership_number="TEST-MEM002",
            member=member,
            plan=self.plan,
            branch=self.branch,
            start_date=today,
            end_date=today + timedelta(days=365),
            status=Membership.Status.ACTIVE,
        )

        return member

    def test_create_reservation(self):
        reservation = ReservationService.create_reservation(
            self.member.id,
            self.book.id,
            self.branch.id,
        )

        self.assertEqual(
            reservation.status,
            Reservation.Status.WAITING,
        )

    def test_duplicate_reservation_rejected(self):
        ReservationService.create_reservation(
            self.member.id,
            self.book.id,
            self.branch.id,
        )

        with self.assertRaises(ValidationError):
            ReservationService.create_reservation(
                self.member.id,
                self.book.id,
                self.branch.id,
            )

    def test_dispatch_next_reservation(self):
        reservation = Reservation.objects.create(
            member=self.member,
            book=self.book,
            branch=self.branch,
            status=Reservation.Status.WAITING,
        )

        result = ReservationService.dispatch_next_reservation(
            self.book.id,
            self.branch.id,
        )

        reservation.refresh_from_db()
        self.copy.refresh_from_db()

        self.assertEqual(result.id, reservation.id)
        self.assertEqual(reservation.status, Reservation.Status.READY)
        self.assertEqual(self.copy.status, BookCopy.Status.RESERVED)
        self.assertEqual(reservation.reserved_copy_id, self.copy.id)
        self.assertIsNotNone(reservation.expires_at)

    def test_no_available_copy_returns_none(self):
        self.copy.status = BookCopy.Status.ISSUED
        self.copy.save()

        result = ReservationService.dispatch_next_reservation(
            self.book.id,
            self.branch.id,
        )

        self.assertIsNone(result)

    def test_reservation_allowed_when_all_copies_are_issued(self):
        self.copy.status = BookCopy.Status.ISSUED
        self.copy.save()

        reservation = ReservationService.create_reservation(
            self.member.id,
            self.book.id,
            self.branch.id,
        )

        self.assertEqual(
            reservation.status,
            Reservation.Status.WAITING,
        )

    def test_fifo_dispatch_selects_oldest_reservation(self):
        second_member = self.create_second_member()
        now = timezone.now()

        first_reservation = Reservation.objects.create(
            member=self.member,
            book=self.book,
            branch=self.branch,
            status=Reservation.Status.WAITING,
            requested_at=now - timedelta(minutes=10),
        )

        second_reservation = Reservation.objects.create(
            member=second_member,
            book=self.book,
            branch=self.branch,
            status=Reservation.Status.WAITING,
            requested_at=now,
        )

        result = ReservationService.dispatch_next_reservation(
            self.book.id,
            self.branch.id,
        )

        first_reservation.refresh_from_db()
        second_reservation.refresh_from_db()

        self.assertEqual(result.id, first_reservation.id)
        self.assertEqual(first_reservation.status, Reservation.Status.READY)
        self.assertEqual(second_reservation.status, Reservation.Status.WAITING)

    def test_cancel_ready_reservation_releases_reserved_copy(self):
        reservation = Reservation.objects.create(
            member=self.member,
            book=self.book,
            branch=self.branch,
            status=Reservation.Status.WAITING,
        )

        ReservationService.dispatch_next_reservation(
            self.book.id,
            self.branch.id,
        )

        reservation.refresh_from_db()
        self.copy.refresh_from_db()

        self.assertEqual(self.copy.status, BookCopy.Status.RESERVED)
        self.assertEqual(reservation.reserved_copy_id, self.copy.id)

        ReservationService.cancel_reservation(reservation.id)

        reservation.refresh_from_db()
        self.copy.refresh_from_db()

        self.assertEqual(
            reservation.status,
            Reservation.Status.CANCELLED,
        )
        self.assertIsNone(reservation.reserved_copy_id)
        self.assertEqual(self.copy.status, BookCopy.Status.AVAILABLE)

    def test_expired_reservation_releases_copy(self):
        reservation = Reservation.objects.create(
            member=self.member,
            book=self.book,
            branch=self.branch,
            status=Reservation.Status.WAITING,
        )

        ReservationService.dispatch_next_reservation(
            self.book.id,
            self.branch.id,
        )

        reservation.refresh_from_db()

        reservation.expires_at = timezone.now() - timedelta(
            minutes=1
        )
        reservation.save(update_fields=["expires_at"])

        expired_count = (
            ReservationService.expire_ready_reservations()
        )

        reservation.refresh_from_db()
        self.copy.refresh_from_db()

        self.assertEqual(expired_count, 1)
        self.assertEqual(
            reservation.status,
            Reservation.Status.EXPIRED,
        )
        self.assertIsNone(reservation.reserved_copy_id)
        self.assertEqual(
            self.copy.status,
            BookCopy.Status.AVAILABLE,
        )

    def test_expiry_dispatches_next_waiting_reservation(self):
        second_member = self.create_second_member()

        first_reservation = Reservation.objects.create(
            member=self.member,
            book=self.book,
            branch=self.branch,
            status=Reservation.Status.WAITING,
        )

        second_reservation = Reservation.objects.create(
            member=second_member,
            book=self.book,
            branch=self.branch,
            status=Reservation.Status.WAITING,
        )

        ReservationService.dispatch_next_reservation(
            self.book.id,
            self.branch.id,
        )

        first_reservation.refresh_from_db()

        first_reservation.expires_at = (
            timezone.now() - timedelta(minutes=1)
        )
        first_reservation.save(update_fields=["expires_at"])

        expired_count = (
            ReservationService.expire_ready_reservations()
        )

        first_reservation.refresh_from_db()
        second_reservation.refresh_from_db()
        self.copy.refresh_from_db()

        self.assertEqual(expired_count, 1)

        self.assertEqual(
            first_reservation.status,
            Reservation.Status.EXPIRED,
        )

        self.assertEqual(
            second_reservation.status,
            Reservation.Status.READY,
        )

        self.assertEqual(
            second_reservation.reserved_copy_id,
            self.copy.id,
        )

        self.assertEqual(
            self.copy.status,
            BookCopy.Status.RESERVED,
        )

