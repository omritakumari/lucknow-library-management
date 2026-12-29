
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.reports.services.report_service import ReportService


class ReportServiceTests(TestCase):

    def test_overview_report_returns_expected_keys(self):
        report = ReportService.get_overview_report()

        expected_keys = [
            "total_books",
            "total_copies",
            "available_copies",
            "issued_copies",
            "total_members",
            "active_members",
            "total_loans",
            "active_loans",
            "overdue_loans",
            "total_fines",
        ]

        for key in expected_keys:
            self.assertIn(key, report)

    def test_inventory_report_returns_list(self):
        report = ReportService.get_inventory_report()
        self.assertIsInstance(report, list)

    def test_circulation_report_returns_expected_keys(self):
        report = ReportService.get_circulation_report()

        for key in [
            "total_loans",
            "issued",
            "returned",
            "overdue",
            "lost",
            "branch_circulation",
        ]:
            self.assertIn(key, report)

    def test_fine_report_returns_expected_keys(self):
        report = ReportService.get_fine_report()

        for key in [
            "total_fines",
            "unpaid_fines",
            "partially_paid_fines",
            "paid_fines",
            "waived_fines",
            "total_assessed",
            "total_paid",
            "total_collected",
            "outstanding_amount",
        ]:
            self.assertIn(key, report)

    def test_empty_fine_report_has_zero_totals(self):
        report = ReportService.get_fine_report()

        self.assertEqual(report["total_assessed"], Decimal("0.00"))
        self.assertEqual(report["total_paid"], Decimal("0.00"))
        self.assertEqual(report["total_collected"], Decimal("0.00"))


class ReportViewTests(TestCase):

    def test_report_home_page(self):
        response = self.client.get(reverse("reports:home"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "reports/report_home.html")

    def test_inventory_page(self):
        response = self.client.get(reverse("reports:inventory"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "reports/inventory_report.html")

    def test_circulation_page(self):
        response = self.client.get(reverse("reports:circulation"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "reports/circulation_report.html")

    def test_fine_page(self):
        response = self.client.get(reverse("reports:fines"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "reports/fine_report.html")
