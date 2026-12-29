


from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.books.models import Book, BookCopy
from apps.members.models import Member, Membership
from apps.circulation.models import Reservation


class ReservationService:

    PICKUP_HOURS = 48

    @staticmethod
    @transaction.atomic
    def create_reservation(member_id, book_id, branch_id):
        today = timezone.localdate()

        member = Member.objects.select_for_update().get(pk=member_id)
        book = Book.objects.select_for_update().get(pk=book_id)

        if member.status != Member.Status.ACTIVE:
            raise ValidationError("Member is not active.")

        if not book.is_active:
            raise ValidationError("This book is inactive.")

        if not BookCopy.objects.filter(
            book=book,
            branch_id=branch_id,
        ).exists():
            raise ValidationError(
                "This book does not exist at the selected branch."
            )

        membership = Membership.objects.filter(
            member=member,
            status=Membership.Status.ACTIVE,
            start_date__lte=today,
            end_date__gte=today,
        ).first()

        if membership is None:
            raise ValidationError(
                "Member does not have a valid active membership."
            )

        existing = Reservation.objects.filter(
            member=member,
            book=book,
            branch_id=branch_id,
            status__in=[
                Reservation.Status.WAITING,
                Reservation.Status.READY,
            ],
        ).exists()

        if existing:
            raise ValidationError(
                "Member already has an active reservation for this book."
            )

        return Reservation.objects.create(
            member=member,
            book=book,
            branch_id=branch_id,
            status=Reservation.Status.WAITING,
        )

    @staticmethod
    @transaction.atomic
    def dispatch_next_reservation(
        book_id,
        branch_id,
        book_copy_id=None,
    ):
        today = timezone.localdate()

        available_copies = BookCopy.objects.select_for_update().filter(
            book_id=book_id,
            branch_id=branch_id,
            status=BookCopy.Status.AVAILABLE,
        )

        if book_copy_id is not None:
            available_copies = available_copies.filter(
                pk=book_copy_id
            )

        book_copy = available_copies.order_by("id").first()

        if book_copy is None:
            return None

        reservations = (
            Reservation.objects.select_for_update()
            .filter(
                book_id=book_id,
                branch_id=branch_id,
                status=Reservation.Status.WAITING,
            )
            .select_related("member")
            .order_by("requested_at", "id")
        )

        for reservation in reservations:
            membership_valid = Membership.objects.filter(
                member=reservation.member,
                status=Membership.Status.ACTIVE,
                start_date__lte=today,
                end_date__gte=today,
            ).exists()

            if (
                reservation.member.status != Member.Status.ACTIVE
                or not membership_valid
            ):
                reservation.status = Reservation.Status.CANCELLED
                reservation.save(
                    update_fields=["status", "updated_at"]
                )
                continue

            now = timezone.now()

            reservation.status = Reservation.Status.READY
            reservation.ready_at = now
            reservation.expires_at = now + timedelta(
                hours=ReservationService.PICKUP_HOURS
            )
            reservation.reserved_copy = book_copy

            reservation.save(
                update_fields=[
                    "status",
                    "ready_at",
                    "expires_at",
                    "reserved_copy",
                    "updated_at",
                ]
            )

            book_copy.status = BookCopy.Status.RESERVED
            book_copy.save(
                update_fields=["status", "updated_at"]
            )

            return reservation

        return None

    @staticmethod
    @transaction.atomic
    def cancel_reservation(reservation_id):
        reservation = Reservation.objects.select_for_update().get(
            pk=reservation_id
        )

        if reservation.status not in [
            Reservation.Status.WAITING,
            Reservation.Status.READY,
        ]:
            raise ValidationError(
                "This reservation cannot be cancelled."
            )

        reserved_copy = None

        if reservation.reserved_copy_id:
            reserved_copy = BookCopy.objects.select_for_update().get(
                pk=reservation.reserved_copy_id
            )

        reservation.status = Reservation.Status.CANCELLED
        reservation.reserved_copy = None

        reservation.save(
            update_fields=[
                "status",
                "reserved_copy",
                "updated_at",
            ]
        )

        if (
            reserved_copy is not None
            and reserved_copy.status == BookCopy.Status.RESERVED
        ):
            reserved_copy.status = BookCopy.Status.AVAILABLE
            reserved_copy.save(
                update_fields=["status", "updated_at"]
            )

            ReservationService.dispatch_next_reservation(
                reservation.book_id,
                reservation.branch_id,
                reserved_copy.id,
            )

        return reservation

    @staticmethod
    @transaction.atomic
    def expire_ready_reservations():
        now = timezone.now()

        expired_reservations = list(
            Reservation.objects.select_for_update()
            .filter(
                status=Reservation.Status.READY,
                expires_at__lte=now,
            )
            .order_by("expires_at", "id")
        )

        expired_count = 0

        for reservation in expired_reservations:
            book_copy = None

            if reservation.reserved_copy_id:
                book_copy = BookCopy.objects.select_for_update().get(
                    pk=reservation.reserved_copy_id
                )

            reservation.status = Reservation.Status.EXPIRED
            reservation.reserved_copy = None

            reservation.save(
                update_fields=[
                    "status",
                    "reserved_copy",
                    "updated_at",
                ]
            )

            if (
                book_copy is not None
                and book_copy.status == BookCopy.Status.RESERVED
            ):
                book_copy.status = BookCopy.Status.AVAILABLE
                book_copy.save(
                    update_fields=["status", "updated_at"]
                )

                ReservationService.dispatch_next_reservation(
                    reservation.book_id,
                    reservation.branch_id,
                    book_copy.id,
                )

            expired_count += 1

        return expired_count
