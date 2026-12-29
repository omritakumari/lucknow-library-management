from django.shortcuts import render

from apps.dashboard.services.dashboard_service import DashboardService


def dashboard_home(request):
    statistics = DashboardService.get_dashboard_statistics()
    branches = DashboardService.get_branch_statistics()
    recent_activity = DashboardService.get_recent_activity(limit=10)

    monthly_issues = DashboardService.get_monthly_book_issues()
    monthly_fines = DashboardService.get_monthly_fine_collection()
    branch_circulation = DashboardService.get_branch_circulation_statistics()

    context = {
        "statistics": statistics,
        "branches": branches,
        "recent_activity": recent_activity,
        "monthly_issues": monthly_issues,
        "monthly_fines": monthly_fines,
        "branch_circulation": branch_circulation,
    }

    return render(
        request,
        "dashboard/dashboard.html",
        context
    )