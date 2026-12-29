
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.circulation.models import Fine, FinePayment


class FinePaymentService:

    @staticmethod
    @transaction.atomic
    def record_payment(
        fine_id,
        amount,
        payment_method,
        transaction_reference="",
        received_by="",
        remarks="",
    ):
        fine = Fine.objects.select_for_update().get(
            pk=fine_id
        )

        amount = Decimal(str(amount))

        if amount <= Decimal("0.00"):
            raise ValidationError(
                "Payment amount must be greater than zero."
            )

        if fine.status in [
            Fine.Status.PAID,
            Fine.Status.WAIVED,
        ]:
            raise ValidationError(
                "This fine is already settled."
            )

        remaining_amount = fine.total_amount - fine.paid_amount

        if amount > remaining_amount:
            raise ValidationError(
                "Payment cannot exceed the remaining fine amount."
            )

        valid_methods = [
            choice[0]
            for choice in FinePayment.PaymentMethod.choices
        ]

        if payment_method not in valid_methods:
            raise ValidationError(
                "Invalid payment method."
            )

        payment = FinePayment.objects.create(
            fine=fine,
            amount=amount,
            payment_method=payment_method,
            transaction_reference=transaction_reference,
            received_by=received_by,
            remarks=remarks,
        )

        fine.paid_amount += amount

        if fine.paid_amount >= fine.total_amount:
            fine.status = Fine.Status.PAID
        else:
            fine.status = Fine.Status.PARTIAL

        fine.save(
            update_fields=[
                "paid_amount",
                "status",
                "updated_at",
            ]
        )

        return payment
