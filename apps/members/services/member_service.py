from django.db.models import Q

from apps.members.models import Member, Membership


class MemberService:

    @staticmethod
    def get_members(search_query="", status=None):
        members = Member.objects.select_related(
            "registration_branch"
        ).all()

        if search_query:
            members = members.filter(
                Q(member_code__icontains=search_query)
                | Q(full_name__icontains=search_query)
                | Q(email__icontains=search_query)
                | Q(phone__icontains=search_query)
            )

        if status:
            members = members.filter(status=status.upper())

        return members.order_by("full_name")

    @staticmethod
    def get_member_by_id(member_id):
        return (
            Member.objects
            .select_related("registration_branch")
            .prefetch_related("memberships__plan", "memberships__branch")
            .filter(id=member_id)
            .first()
        )

    @staticmethod
    def get_member_statistics():
        return {
            "total_members": Member.objects.count(),
            "active_members": Member.objects.filter(
                status=Member.Status.ACTIVE
            ).count(),
            "inactive_members": Member.objects.filter(
                status=Member.Status.INACTIVE
            ).count(),
            "suspended_members": Member.objects.filter(
                status=Member.Status.SUSPENDED
            ).count(),
            "total_memberships": Membership.objects.count(),
        }