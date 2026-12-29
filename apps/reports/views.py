
from django.shortcuts import render

from apps.reports.services.report_service import ReportService


def report_home(request):
    context = {
        "overview": ReportService.get_overview_report(),
    }

    return render(
        request,
        "reports/report_home.html",
        context,
    )


def inventory_report(request):
    context = {
        "inventory": ReportService.get_inventory_report(),
    }

    return render(
        request,
        "reports/inventory_report.html",
        context,
    )


def circulation_report(request):
    context = {
        "circulation": ReportService.get_circulation_report(),
    }

    return render(
        request,
        "reports/circulation_report.html",
        context,
    )


def fine_report(request):
    context = {
        "fine_report": ReportService.get_fine_report(),
    }

    return render(
        request,
        "reports/fine_report.html",
        context,
    )
