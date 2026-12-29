
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.branches.models import Branch
from apps.members.models import Member, Membership, MembershipPlan


class Command(BaseCommand):
    help = "Create default membership plans and sample library members."

    @transaction.atomic
    def handle(self, *args, **options):
        plans_data = [
            {
                "name": "Student",
                "membership_fee": 300,
                "duration_days": 365,
                "max_books_allowed": 3,
                "loan_period_days": 14,
                "fine_cap": 300,
            },
            {
                "name": "Regular",
                "membership_fee": 600,
                "duration_days": 365,
                "max_books_allowed": 5,
                "loan_period_days": 21,
                "fine_cap": 500,
            },
            {
                "name": "Premium",
                "membership_fee": 1000,
                "duration_days": 365,
                "max_books_allowed": 10,
                "loan_period_days": 30,
                "fine_cap": 1000,
            },
        ]

        for data in plans_data:
            MembershipPlan.objects.update_or_create(
                name=data["name"],
                defaults=data,
            )

        members_data = [
            ("MEM001", "Aarav Sharma", "0000000001", "aarav@example.com", "LKO-HZG", "Student"),
            ("MEM002", "Priya Verma", "0000000002", "priya@example.com", "LKO-GN", "Regular"),
            ("MEM003", "Rahul Singh", "0000000003", "rahul@example.com", "LKO-ALG", "Premium"),
            ("MEM004", "Neha Gupta", "0000000004", "neha@example.com", "LKO-HZG", "Student"),
            ("MEM005", "Amit Kumar", "0000000005", "amit@example.com", "LKO-GN", "Regular"),
            ("MEM006", "Sneha Mishra", "0000000006", "sneha@example.com", "LKO-ALG", "Premium"),
        ]

        today = timezone.localdate()

        for code, name, phone, email, branch_code, plan_name in members_data:
            branch = Branch.objects.get(branch_code=branch_code)
            plan = MembershipPlan.objects.get(name=plan_name)

            member, _ = Member.objects.get_or_create(
                member_code=code,
                defaults={
                    "full_name": name,
                    "phone": phone,
                    "email": email,
                    "registration_branch": branch,
                    "status": Member.Status.ACTIVE,
                },
            )

            Membership.objects.get_or_create(
                membership_number=f"MS-{code}",
                defaults={
                    "member": member,
                    "plan": plan,
                    "branch": branch,
                    "start_date": today,
                    "end_date": today + timedelta(days=plan.duration_days),
                    "status": Membership.Status.ACTIVE,
                    "amount_paid": plan.membership_fee,
                },
            )

        self.stdout.write(
            self.style.SUCCESS("Sample membership data created successfully.")
        )
        self.stdout.write(f"Membership plans: {MembershipPlan.objects.count()}")
        self.stdout.write(f"Members: {Member.objects.count()}")
        self.stdout.write(f"Membership records: {Membership.objects.count()}")
        self.stdout.write(f"Branches: {Branch.objects.count()}")
